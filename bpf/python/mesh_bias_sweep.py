#!/usr/bin/env python3
"""Nine-point mesh bias sweep, run from ~/analog_ic/bpf/python."""
import csv
import itertools
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

SIM = Path(__file__).resolve().parent.parent / 'simulation'
SOURCE = SIM / 'bpf_mesh_best_snapshot.spice'
DEST = SIM / 'mesh_vg2_vg3_sweep'
BASE = dict(power=0.008299896, peak_gain=21.2182,
            center_freq=2226730000.0, bandwidth=63537000.0)
METRICS = ('power', 'peak_gain', 'center_freq', 'bandwidth', 'quality_factor',
           'residual_pp', 'residual_left', 'residual_right')
NUM = r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?'


def change_bias(netlist, name, voltage):
    pattern = rf'(?im)^(\s*{name}[ \t]+\S+[ \t]+\S+[ \t]+(?:DC[ \t]+)?){NUM}(?=[ \t]*$|[ \t]+)'
    result, n = re.subn(pattern, lambda m: m.group(1) + f'{voltage:.9f}', netlist)
    if n != 1:
        raise ValueError(f'Expected one numeric source {name}, found {n}')
    return result


def measurements(output):
    values = {}
    for name in METRICS:
        match = re.search(rf'(?im)^\s*{name}\s*=\s*({NUM})', output)
        if match:
            values[name] = float(match.group(1))
    missing = set(METRICS) - values.keys()
    if missing or not all(math.isfinite(v) for v in values.values()):
        raise ValueError(f'Missing or nonfinite measurements: {sorted(missing)}')
    if any(values[k] <= 0 for k in ('center_freq', 'bandwidth', 'quality_factor')) or values['power'] < 0:
        raise ValueError('Nonphysical measurement')
    return values


def evaluate(v):
    gain_ratio = 10 ** ((v['peak_gain'] - BASE['peak_gain']) / 20)
    freq_ratio = v['center_freq'] / BASE['center_freq']
    bw_ratio = v['bandwidth'] / BASE['bandwidth']
    power_ratio = v['power'] / BASE['power']
    settled = all(0 <= v[k] < 1e-6 for k in METRICS[-3:])
    checks = (.95 <= gain_ratio <= 1.05, .95 <= freq_ratio <= 1.05,
              .8 <= bw_ratio <= 1.2, power_ratio <= 1.2, settled)
    # Standalone ranking, not an assertion of exact algo3 cost equivalence.
    score = sum((math.log(r)/t)**2 for r,t in ((gain_ratio,.05),(freq_ratio,.05),(bw_ratio,.20)))
    score += (max(0, power_ratio-1.2)/.2)**2
    status = 'pass' if all(checks) else ('settled' if settled else 'unsettled')
    return status, score, sum(checks)


def main():
    if not SOURCE.is_file():
        raise SystemExit(f'Missing {SOURCE}')
    if not shutil.which('ngspice'):
        raise SystemExit('ngspice is not on PATH')
    original = SOURCE.read_text()
    # Check that this is the expected snapshot before launching simulations.
    for name, expected in [('VG2',1.329),('VG3',1.328)]:
        m = re.search(rf'(?im)^\s*{name}[ \t]+\S+[ \t]+\S+[ \t]+(?:DC[ \t]+)?({NUM})(?=[ \t]*$|[ \t]+)', original)
        if not m or abs(float(m.group(1))-expected)>1e-6:
            raise SystemExit(f'{name} in source does not match expected {expected} V; check snapshot.')
    if DEST.exists():
        raise SystemExit(f'{DEST} already exists; rename it before rerunning to preserve results.')
    DEST.mkdir()
    fields = ['vg2','vg3','status','score','criteria_passed',*METRICS,'netlist','error']
    valid = []
    with (DEST/'results.csv').open('w', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        for i,(vg2,vg3) in enumerate(itertools.product((1.329,1.299,1.359),(1.328,1.298,1.358)),1):
            label = f'vg2_{vg2:.3f}_vg3_{vg3:.3f}'
            path = DEST / (label+'.spice')
            path.write_text(change_bias(change_bias(original,'VG2',vg2),'VG3',vg3))
            row = dict(vg2=vg2,vg3=vg3,netlist=str(path),status='invalid')
            print(f'[{i}/9] VG2={vg2:.3f} VG3={vg3:.3f}', flush=True)
            try:
                proc = subprocess.run(['ngspice','-b',str(path)],cwd=SIM,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
                (DEST/(label+'.log')).write_text(proc.stdout)
                if proc.returncode or re.search(r'(?im)^\s*fatal error:',proc.stdout):
                    raise ValueError(f'ngspice failed (return code {proc.returncode}); inspect log')
                v = measurements(proc.stdout)
                status, score, count = evaluate(v)
                row.update(v,status=status,score=score,criteria_passed=count)
                valid.append(row)
                print(f'  {status}: f={v["center_freq"]/1e9:.6f} GHz, gain={v["peak_gain"]:.4f} dB, BW={v["bandwidth"]/1e6:.3f} MHz, score={score:.4f}',flush=True)
            except (ValueError,OSError) as e:
                row['error']=str(e)
                print(f'  invalid: {e}',flush=True)
            writer.writerow(row)
            handle.flush()
            if i == 1 and row['status'] == 'invalid':
                raise SystemExit('Center-point simulation failed; inspect its log before continuing.')
    settled = [r for r in valid if r['status'] in ('pass','settled')]
    if not settled:
        raise SystemExit('No settled candidate. Original snapshot preserved.')
    best = min(settled,key=lambda r:(r['status']!='pass',r['score']))
    shutil.copyfile(best['netlist'],DEST/'best.spice')
    print('\nBEST SETTLED:',best)
    print('Best netlist:', DEST/'best.spice')
    print('CSV:', DEST/'results.csv')

if __name__ == '__main__':
    main()
