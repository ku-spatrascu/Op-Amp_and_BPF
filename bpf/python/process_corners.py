#!/usr/bin/env python3
"""Fixed-bias process-corner characterization of six analog circuits.
Place next to the previously used key_test.py. No third-party dependencies.
"""
import argparse
import csv
import hashlib
import json
import math
import re
import shutil
from datetime import datetime
from pathlib import Path
import key_test as kt

CORNERS = ('typical', 'ff', 'ss', 'fs', 'sf')
ARCHS = ('original', 'vector', 'mesh')
MODEL = re.compile(r'(?im)^(\s*\.lib[ \t]+(?:"[^"\n]*sm141064\.ngspice"|\'[^\'\n]*sm141064\.ngspice\'|[^\s"\']*sm141064\.ngspice)[ \t]+)(\S+)([^\n]*)$')


def at_corner(source, corner):
    matches = list(MODEL.finditer(source))
    if len(matches) != 1:
        raise ValueError('Expected one external sm141064.ngspice .lib line; found ' + str(len(matches)))
    if matches[0][2].lower() != 'typical':
        raise ValueError('Source is not at typical corner; use final TT netlist')
    text = MODEL.sub(lambda m: m[1] + corner + m[3], source)
    # Preserve all other models (including passive corners), circuit elements and biases.
    # Explicitly set nominal temperature without changing model TNOM.
    if re.search(r'(?im)^\s*\.temp\b', text):
        text = re.sub(r'(?im)^\s*\.temp[^\n]*', '.temp 27', text)
    else:
        text = re.sub(r'(?im)^([ \t]*\.end[ \t]*)$', r'.temp 27\n\1', text, count=1)
    if not re.search(r'(?im)^\s*\.temp\s+27\s*$', text):
        raise ValueError('Could not set nominal temperature')
    if re.search(r'(?im)^\s*(?:set\s+temp\b|alter(?:param)?\b|reset\b)', text):
        raise ValueError('Remove interactive temperature/alter/reset commands from source')
    for param in ('sw_stat_global', 'sw_stat_mismatch'):
        # Existing explicit settings must be zero; otherwise insert override.
        pattern = rf'(?im)^\s*\.param\s+{param}\s*=\s*(\S+)'
        p = re.search(pattern, text)
        if p and p[1] != '0':
            raise ValueError(f'{param} must be 0 for deterministic process corners')
        if not p:
            text = re.sub(r'(?im)^([ \t]*\.end[ \t]*)$', f'.param {param}=0\n' + r'\1', text, count=1)
    return text


def valid(d, kind, err):
    fields = kt.BPF if kind == 'bpf' else kt.OP
    missing = [k for k in fields if k not in d]
    nonpositive = [k for k in (('center_freq','bandwidth','quality_factor','power') if kind == 'bpf' else ('gain_vv','unity_freq')) if k in d and d[k] <= 0]
    if err or missing or nonpositive:
        return 'unresolved', '; '.join(filter(None, [err, 'missing '+','.join(missing) if missing else '', 'nonpositive '+','.join(nonpositive) if nonpositive else '']))
    if kind == 'bpf':
        if any(d[k] < 0 for k in kt.RES): return 'unresolved', 'negative residual'
        if not math.isclose(d['quality_factor'], d['center_freq']/d['bandwidth'], rel_tol=.002): return 'unresolved', 'inconsistent Q'
        if any(d[k] >= 1e-6 for k in kt.RES): return 'unsettled', ''
    return 'measured', ''


def compare(row, ref, kind):
    if not ref or row['status'] == 'unresolved' or ref['status'] == 'unresolved': return 'unresolved'
    if ref['status'] == 'unsettled': return 'reference_unsettled'
    if row['status'] == 'unsettled': return 'unsettled'
    return kt.classify(row, ref, kind, .05, .05, True)


def delta(row, ref, kind):
    if not ref or ref['status'] == 'unresolved' or row['status'] == 'unresolved': return {}
    keys = ('peak_gain','center_freq','bandwidth','power') if kind == 'bpf' else ('gain_vv','unity_freq','power','vout_dc')
    out = {}
    for k in keys:
        if k not in row or k not in ref: continue
        if k == 'peak_gain':
            out['gain_pct'] = 100*math.expm1((row[k]-ref[k])*math.log(10)/20) if abs(row[k]-ref[k]) < 6000 else ''
        elif k == 'gain_vv':
            out['gain_pct'] = 100*(row[k]/ref[k]-1) if ref[k] else ''
        elif k == 'vout_dc': out['vout_delta_v'] = row[k]-ref[k]
        else: out[k+'_pct'] = 100*(row[k]/ref[k]-1) if ref[k] else ''
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=Path.home()/'analog_ic')
    p.add_argument('--opamp-original', type=Path, help='Override original opamp source')
    p.add_argument('--opamp-nodes', nargs=3, default=['net2','net8','net7'], metavar=('OUT','INP','INN'))
    p.add_argument('--kind', choices=['all','opamp','bpf'], default='all')
    p.add_argument('--tt-only', action='store_true', help='Run only six typical-corner checks first')
    p.add_argument('--timeout', type=float, default=300)
    p.add_argument('--out', type=Path)
    a = p.parse_args()
    if not shutil.which('ngspice'): p.error('ngspice not on PATH')
    root = a.root.expanduser().resolve(); sim = root/'bpf'/'simulation'
    kinds = ('opamp','bpf') if a.kind == 'all' else (a.kind,)
    sources = {}
    for kind in kinds:
        for arch in ARCHS:
            path = (a.opamp_original or root/'opamp'/'simulation'/'opamp_optimized.spice') if (kind,arch)==('opamp','original') else sim/(f'{kind}_original.spice' if arch=='original' else f'{kind}_{arch}_calibrated.spice')
            path = path.expanduser().resolve(); text = path.read_text()
            at_corner(text, 'typical')
            if arch != 'original': kt.discover(text,kind,arch) # Validate native correct keys, no rewiring.
            sources[kind,arch] = (path,text)
    dest = (a.out or sim/('process_corners_'+datetime.now().strftime('%Y%m%d_%H%M%S'))).resolve()
    dest.mkdir(parents=True,exist_ok=False); (dest/'logs').mkdir(); (dest/'netlists').mkdir()
    cs = CORNERS[:1] if a.tt_only else CORNERS
    meta = {'temperature_c':27,'corners':cs,'opamp_nodes':a.opamp_nodes,'sources':{f'{k}_{ar}':{'path':str(path),'sha256':hashlib.sha256(text.encode()).hexdigest()} for (k,ar),(path,text) in sources.items()},'scope':'native correct key, fixed biases; process only; schematic simulation'}
    (dest/'manifest.json').write_text(json.dumps(meta,indent=2))
    rows = {}; metrics = list(dict.fromkeys((*kt.OP,*kt.BPF)))
    change_fields = ['gain_pct','unity_freq_pct','center_freq_pct','bandwidth_pct','power_pct','vout_delta_v']
    fields = ['circuit','architecture','corner','status','error','vs_own_tt','vs_original_same_corner','vs_original_tt',*metrics,'gain_db',*[f'{prefix}_{k}' for prefix in ('own_tt','same_corner_original') for k in change_fields]]
    with (dest/'results.csv').open('w',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=fields); writer.writeheader()
        for corner in cs:
            for kind in kinds:
                for arch in ARCHS:
                    path,text = sources[kind,arch]; label=f'{kind}_{arch}_{corner}'
                    trial=at_corner(text,corner)
                    (dest/'netlists'/f'{label}.spice').write_text(kt.control(trial,kind,True,a.opamp_nodes))
                    d,err=kt.simulate(trial,kind,True,a.opamp_nodes,path.parent,a.timeout,dest/'logs'/f'{label}.log')
                    status,reason=valid(d,kind,err)
                    row=dict(circuit=kind,architecture=arch,corner=corner,status=status,error=reason,**d)
                    if kind=='opamp' and d.get('gain_vv',0)>0: row['gain_db']=20*math.log10(d['gain_vv'])
                    if kind=='bpf' and 'peak_gain' in d: row['gain_db']=d['peak_gain']
                    rows[kind,arch,corner]=row
                    tt=rows.get((kind,arch,'typical')); same=rows.get((kind,'original',corner)); base=rows.get((kind,'original','typical'))
                    row.update(vs_own_tt=compare(row,tt,kind),vs_original_same_corner=compare(row,same,kind),vs_original_tt=compare(row,base,kind))
                    for prefix,ref in [('own_tt',tt),('same_corner_original',same)]:
                        row.update({f'{prefix}_{k}':v for k,v in delta(row,ref,kind).items()})
                    writer.writerow(row); f.flush()
                    print(f'{label}: {status}; gain={row.get("gain_db","NA")} dB; f={d.get("unity_freq",d.get("center_freq","NA"))} Hz; own_TT={row["vs_own_tt"]}; same_corner_original={row["vs_original_same_corner"]} {reason}',flush=True)
    print('Results:',dest,flush=True)

if __name__=='__main__': main()
