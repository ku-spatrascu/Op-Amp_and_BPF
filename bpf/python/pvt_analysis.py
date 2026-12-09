#!/usr/bin/env python3
"""Combined PVT sweep of the six final schematic netlists.
Place beside process_corners.py and key_test.py. Standard library only.
Original netlists are never edited. See --help for smaller sweeps.
"""
import argparse
import csv
import hashlib
import itertools
import json
import math
import re
import shutil
from collections import Counter
from datetime import datetime
from pathlib import Path

import key_test as kt
import process_corners as pc

NOMINAL = ('typical', 3.0, 27.0)
TEMPS = (-40.0, 0.0, 27.0, 85.0, 125.0)
VOLTS = (2.85, 3.0, 3.15)
POWER = re.compile(r'(?im)^([ \t]*let[ \t]+power[ \t]*=)[^\n]*$')


def dc_sources(source):
    result = {}
    for i, t in kt.circuit_lines(source):
        if not t[0].lower().startswith('v') or len(t) not in (4, 5):
            continue
        if t[2].lower() not in ('0', 'gnd'):
            continue
        j = 4 if t[3].lower() == 'dc' else 3
        if len(t) != j+1:
            continue
        try:
            v = float(t[j])
        except ValueError:
            continue
        if not math.isfinite(v):
            raise ValueError('Invalid source voltage: '+t[0])
        result[t[0].lower()] = (i, t, j, v)
    return result


def supply_plan(source, kind, arch):
    """Shift high rails by delta VDD; leave absolute low biases unchanged.
    A calibrated high rail retains its nominal offset from VDD.
    Key voltages are identified by actual formal K0...K4 connections.
    """
    supplies = dc_sources(source)
    primary = 'v1' if kind == 'opamp' else 'vdd'
    if primary not in supplies or not math.isclose(supplies[primary][3], 3., abs_tol=1e-8):
        raise ValueError(f'{kind}_{arch}: expected {primary}=3 V')
    names = {primary}
    if kind == 'bpf':
        names.add('vbp')  # PMOS well supply tracks VDD
    elif arch != 'original':
        # Keep each calibrated high-side rail offset relative to VDD.
        # VBN remains at its nominal absolute voltage (GND is fixed).
        names.update(('v4', 'v5', 'vbp'))
    for name in names:
        if name not in supplies or not 2.8 <= supplies[name][3] <= 3.2:
            raise ValueError(f'{kind}_{arch}: missing/unexpected high rail {name}')
    key_nodes = set()
    if arch != 'original':
        lines = source.splitlines()
        for i, indices, _, bits in kt.discover(source, kind, arch):
            tokens = lines[i].split()
            for j, bit in zip(indices, bits):
                if bit == '1':
                    key_nodes.add(tokens[j].lower())
        for node in key_nodes:
            matches = [n for n, (_, t, _, v) in supplies.items()
                       if t[1].lower() == node and math.isclose(v, 3., abs_tol=1e-8)]
            if len(matches) != 1:
                raise ValueError('Cannot uniquely resolve 3 V key rail '+node)
            names.add(matches[0])
    return {name: supplies[name][3] for name in sorted(names)}


def make_trial(source, kind, plan, corner, voltage, temp):
    # Modify original lines before process_corners.at_corner adds .temp/.param.
    lines = source.splitlines()
    rails = dc_sources(source)
    actual = {}
    for name, nominal in plan.items():
        i, tokens, j, v = rails[name]
        if v != nominal:
            raise ValueError('Source changed: '+name)
        new_v = v + voltage - 3.
        actual[name] = new_v
        if voltage != 3.:
            tokens[j] = format(new_v, '.12g')
            lines[i] = ' '.join(tokens)
    text = pc.at_corner('\n'.join(lines)+'\n', corner)
    text, n = re.subn(r'(?im)^[ \t]*\.temp[ \t]+27[ \t]*$', f'.temp {temp:g}', text)
    if n != 1:
        raise ValueError('Expected exactly one .temp directive')
    if kind == 'bpf':
        # Preserve the original VDD+VBP power definition, but use actual voltages.
        if len(POWER.findall(text)) != 1:
            raise ValueError('Expected exactly one BPF power calculation')
        def power(m):
            old = re.sub(r'\s+', '', m.group(0).lower())
            if old != 'letpower=-3*(i(vdd)+i(vbp))':
                raise ValueError('Unexpected BPF power definition: '+m.group(0))
            if voltage == 3.:
                return m.group(0)
            return m[1]+f' -({actual["vdd"]:.12g})*i(VDD)-({actual["vbp"]:.12g})*i(VBP)'
        text = POWER.sub(power, text)
    return text, actual


def grid(axis_only=False, quick=False, tt_only=False):
    temps = (-40., 27., 125.) if quick else TEMPS
    corners = ('typical',) if tt_only else pc.CORNERS
    items = list(itertools.product(corners, VOLTS, temps))
    if axis_only:
        items = [x for x in items if sum(a != b for a,b in zip(x,NOMINAL)) <= 1]
    # First nominal, then one-variable sweeps, then joint corners.
    return sorted(items, key=lambda x: sum(a != b for a,b in zip(x,NOMINAL)))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path.home()/'analog_ic')
    p.add_argument('--out', type=Path)
    p.add_argument('--kind', choices=['all','opamp','bpf'], default='all')
    p.add_argument('--quick', action='store_true', help='Three temperatures instead of five')
    p.add_argument('--axis-only', action='store_true', help='One factor at a time, not full factorial')
    p.add_argument('--tt-only', action='store_true', help='Only typical process, with voltage/temperature variations')
    p.add_argument('--nominal-only', action='store_true', help='Validate the six TT/3 V/27 C references')
    p.add_argument('--opamp-original', type=Path)
    p.add_argument('--opamp-nodes', nargs=3, default=['net2','net8','net7'])
    p.add_argument('--timeout', type=float, default=300)
    a = p.parse_args()
    if a.timeout <= 0: p.error('Timeout must be positive')
    if not shutil.which('ngspice'): p.error('ngspice not on PATH')
    root = a.root.expanduser().resolve(); sim = root/'bpf'/'simulation'
    kinds = ('opamp','bpf') if a.kind=='all' else (a.kind,)
    sources = {}; plans = {}
    for kind in kinds:
        for arch in pc.ARCHS:
            path = (a.opamp_original or root/'opamp'/'simulation'/'opamp_optimized.spice') if (kind,arch)==('opamp','original') else sim/(f'{kind}_original.spice' if arch=='original' else f'{kind}_{arch}_calibrated.spice')
            path=path.expanduser().resolve(); text=path.read_text()
            plan=supply_plan(text,kind,arch)
            # Fail before starting if any source has incompatible measurements.
            trial,_=make_trial(text,kind,plan,*NOMINAL)
            kt.control(trial,kind,True,a.opamp_nodes)
            sources[kind,arch]=(path,text); plans[kind,arch]=plan
            print(f'{kind}_{arch}: tracking high rails {plan}',flush=True)
    conditions = [NOMINAL] if a.nominal_only else grid(a.axis_only,a.quick,a.tt_only)
    count=len(conditions)*len(sources)
    dest=(a.out or sim/('pvt_'+datetime.now().strftime('%Y%m%d_%H%M%S'))).expanduser().resolve()
    dest.mkdir(parents=True,exist_ok=False); (dest/'logs').mkdir(); (dest/'netlists').mkdir()
    meta={'planned_simulations':count,'conditions':conditions,'nominal':NOMINAL,
          'scope':'schematic, native correct keys, deterministic MOS corners, fixed low-side and gate/current biases, high-side rails track VDD at fixed nominal offsets; no recalibration',
          'power_definition':'BPF VDD+VBP only; opamp inherited key_test DC-source power',
          'sources':{f'{k}_{ar}':{'path':str(path),'sha256':hashlib.sha256(text.encode()).hexdigest(),'tracking_rails_nominal_v':plans[k,ar]} for (k,ar),(path,text) in sources.items()},'opamp_nodes':a.opamp_nodes}
    (dest/'manifest.json').write_text(json.dumps(meta,indent=2)+'\n')
    metrics=list(dict.fromkeys((*kt.OP,*kt.BPF)))
    changes=['gain_pct','unity_freq_pct','center_freq_pct','bandwidth_pct','power_pct','vout_delta_v']
    fields=['circuit','architecture','corner','vdd_v','temperature_c','status','error','settling','vs_own_nominal','vs_original_same_pvt','vs_original_nominal',*metrics,'gain_db',*[f'{prefix}_{k}' for prefix in ('own_nominal','same_pvt_original') for k in changes],'tracking_rails_v']
    rows={}; counts={}; done=0
    print(f'{count} simulations; output: {dest}',flush=True)
    with (dest/'results.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader()
        for corner,vdd,temp in conditions:
            condition=(corner,vdd,temp)
            for kind in kinds:
                for arch in pc.ARCHS:
                    path,text=sources[kind,arch]
                    label=f'{kind}_{arch}_{corner}_v{vdd:g}_t{temp:g}'
                    trial,actual=make_trial(text,kind,plans[kind,arch],*condition)
                    (dest/'netlists'/f'{label}.spice').write_text(kt.control(trial,kind,True,a.opamp_nodes))
                    d,err=kt.simulate(trial,kind,True,a.opamp_nodes,path.parent,a.timeout,dest/'logs'/f'{label}.log')
                    status,reason=pc.valid(d,kind,err)
                    settling='not_tested'
                    if kind=='bpf':
                        settling='unresolved'
                        if not err and all(k in d and d[k]>=0 for k in kt.RES):
                            settling='settled' if all(d[k]<1e-6 for k in kt.RES) else 'unsettled'
                    row=dict(circuit=kind,architecture=arch,corner=corner,vdd_v=vdd,temperature_c=temp,status=status,error=reason,settling=settling,tracking_rails_v=json.dumps(actual,sort_keys=True),**d)
                    if kind=='opamp' and d.get('gain_vv',0)>0: row['gain_db']=20*math.log10(d['gain_vv'])
                    elif kind=='bpf' and 'peak_gain' in d: row['gain_db']=d['peak_gain']
                    rows[kind,arch,condition]=row
                    own=rows.get((kind,arch,NOMINAL)); same=rows.get((kind,'original',condition)); base=rows.get((kind,'original',NOMINAL))
                    row.update(vs_own_nominal=pc.compare(row,own,kind),vs_original_same_pvt=pc.compare(row,same,kind),vs_original_nominal=pc.compare(row,base,kind))
                    for prefix,ref in [('own_nominal',own),('same_pvt_original',same)]:
                        row.update({f'{prefix}_{k}':v for k,v in pc.delta(row,ref,kind).items()})
                    writer.writerow(row); f.flush(); done+=1
                    c=counts.setdefault(f'{kind}_{arch}',Counter())
                    c['tested']+=1; c['status_'+status]+=1; c['own_nominal_'+row['vs_own_nominal']]+=1; c['same_pvt_original_'+row['vs_original_same_pvt']]+=1; c['settling_'+settling]+=1
                    summary={'completed':done,'planned':count,'complete':done==count,'by_design':{k:dict(v) for k,v in counts.items()}}
                    (dest/'summary.json').write_text(json.dumps(summary,indent=2)+'\n')
                    print(f'{done}/{count} {label}: {status}; gain={row.get("gain_db","NA")} dB; f={d.get("unity_freq",d.get("center_freq","NA"))} Hz; own={row["vs_own_nominal"]}; original={row["vs_original_same_pvt"]} {reason}',flush=True)
    print('Results:',dest,flush=True)

if __name__=='__main__': main()
