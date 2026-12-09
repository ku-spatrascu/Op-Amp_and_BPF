#!/usr/bin/env python3
"""Generate separate conventional-body MOS area-estimation cores.
Run alongside prepare_layout.py. Never modifies source circuits or mos_cores.
"""
import argparse
import json
import hashlib
from decimal import Decimal as D
from pathlib import Path
from collections import Counter
from prepare_layout import convert, norm, voltage, um, dim

NAMES = [f'{c}_{a}_core' for c in ('opamp','bpf') for a in ('original','vector','mesh')]


def standardize(text, report, name, floor):
    circuit = name.split('_')[0]
    omitted = [x.split() for x in report['omitted']]
    sources = {t[0].lower(): t for t in omitted if t[0].lower().startswith('v')}
    def rail(s):
        t = sources.get(s.lower(), [])
        if len(t) < 4 or norm(t[2]) != 'gnd' or voltage(' '.join(t)) != 3.0:
            raise ValueError(f'{name}: {s} is not a verified 3 V ground-referenced supply')
        return norm(t[1])
    retained_rails = {}
    if circuit == 'opamp':
        supply = rail('v1')
        # The original converter may name the supply IBIAS_SRC if I0 occurs first.
        currents = [t for t in omitted if t[0].lower().startswith('i')]
        ports = report['ports']
        aliases = {}
        if 'IBIAS_SRC' in ports:
            if len(currents) != 1 or norm(currents[0][1]) != supply:
                raise ValueError(f'{name}: cannot verify IBIAS_SRC is the 3 V supply')
            aliases['ibias_src'] = 'VDD'
        if 'VDD' not in ports and not aliases:
            raise ValueError(f'{name}: missing verified supply port')
        for s in ('V4','V5'):
            if s in ports:
                try:
                    rail(s)
                except ValueError:
                    # Preserve the local digital supply and its PMOS well tie.
                    # It is not an independent analog body-bias port.
                    retained_rails[s] = ' '.join(sources.get(s.lower(), [])) or 'source unavailable'
                else:
                    aliases[s.lower()] = 'VDD'
        body_only = {'vbn','vbp'}
    else:
        rail('vdd'); rail('vbp')
        aliases = {'vbp':'VDD'}
        body_only = set()
    def rename(n):
        return aliases.get(n.lower(), n)
    rows=[]; changed=[]; resized=[]; old_total=D(0); new_total=D(0)
    counts=Counter(); actual_ports=None
    for line in text.splitlines():
        t=line.split()
        if not t or t[0].startswith('*'): continue
        if t[0].lower()=='.subckt':
            if actual_ports is not None or t[1]!=name: raise ValueError('Unexpected subcircuit')
            actual_ports=t[2:]; continue
        if t[0].lower()=='.ends': continue
        if len(t)<9 or not t[0].upper().startswith('XM') or t[5] not in ('nfet_03v3','pfet_03v3'):
            raise ValueError('Unexpected flattened element: '+line)
        if any(n.lower() in body_only for n in t[1:4]):
            raise ValueError('Body bias port also used as signal: '+line)
        old_body=t[4]
        t[1:5]=[rename(n) for n in t[1:5]]
        t[4] = ('GND' if t[5]=='nfet_03v3' else
                old_body if old_body in retained_rails else 'VDD')
        if old_body!=t[4]: changed.append([t[0],old_body,t[4]])
        w_indices=[i for i in range(6,len(t)) if t[i].lower().startswith('w=')]
        if len(w_indices)!=1: raise ValueError('Expected one W parameter')
        i=w_indices[0]; w=um(t[i].split('=',1)[1]); new=max(w,floor)
        old_total+=w; new_total+=new
        if new!=w:
            t[i]='W='+dim(new); resized.append([t[0],str(w),str(new)])
        counts[t[5]]+=1; rows.append(t)
    if actual_ports!=report['ports'] or len(rows)!=report['layout_mos'] or old_total!=D(report['total_width_um']):
        raise ValueError(f'{name}: core disagrees with conversion report')
    used={n.lower() for t in rows for n in t[1:5]}
    ports=list(dict.fromkeys(rename(n) for n in actual_ports if rename(n).lower() in used))
    if 'VDD' not in ports or 'GND' not in ports: raise ValueError('Missing supply ports')
    if {n for n in ports if n.startswith('KEY_')} != {n for n in actual_ports if n.startswith('KEY_')}:
        raise ValueError('Key ports changed')
    newname=name.replace('_core','_std_core')
    result='\n'.join(['* AREA ESTIMATE ONLY; conventional bodies; no capacitors/testbench',
                      '* Not electrically equivalent to calibrated independently biased schematic',
                      '.subckt '+newname+' '+' '.join(ports),
                      *(' '.join(t) for t in rows),'.ends '+newname])+'\n'
    return newname,result,{'physical_mos':len(rows),'counts':dict(counts),'ports':ports,'supply_aliases':aliases,
        'retained_auxiliary_supplies':retained_rails, 'body_changes':changed,'width_changes':resized,'original_width_um':str(old_total),'standardized_width_um':str(new_total),
        'minimum_width_um':str(floor),'removed_ports':[p for p in actual_ports if p not in ports]}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path.home()/'analog_ic')
    p.add_argument('--min-width',type=D,default=D('.22'),help='um; do not increase before device tests')
    p.add_argument('--out',type=Path)
    a=p.parse_args()
    if not a.min_width.is_finite() or not D('.22')<=a.min_width<=D(10): p.error('invalid width floor')
    base=a.root/'layout_comparison'; src=base/'mos_cores'
    out=a.out or base/('standardized_cores' if a.min_width==D('.22') else 'standardized_cores_w'+str(a.min_width))
    if out.exists() and any(out.iterdir()): p.error(f'{out} not empty; choose --out')
    reports=json.loads((src/'conversion_report.json').read_text())['designs']
    outputs=[]
    for name in NAMES:
        r=reports[name]; source=Path(r['source']); c,arch,_=name.split('_')
        if hashlib.sha256(source.read_bytes()).hexdigest()!=r['source_sha256']:
            raise ValueError(f'{source} changed since conversion; regenerate mos_cores separately first')
        current=(src/(name+'.spice')).read_text()
        recreated,_=convert(source,c,arch,name)
        if current!=recreated: raise ValueError(f'{name}: existing core differs from reproducible conversion')
        outputs.append(standardize(current,r,name,a.min_width))
    out.mkdir(parents=True,exist_ok=True)
    summary={}
    for name,contents,r in outputs:
        (out/(name+'.spice')).write_text(contents); summary[name]=r
        print(f'{name}: {r["physical_mos"]} MOS; body changes={len(r["body_changes"])}; resized={len(r["width_changes"])}; total W={r["standardized_width_um"]} um')
        for rail_name, source_line in r['retained_auxiliary_supplies'].items():
            print(f'  Retained {rail_name} as separate logic supply: {source_line}')
    (out/'standardization_report.json').write_text(json.dumps(summary,indent=2)+'\n')
    print('Output:',out)

if __name__=='__main__': main()
