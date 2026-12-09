#!/usr/bin/env python3
"""Convert the six calibrated/reference SPICE circuits to MBG MOS-only cores.
No source files are modified. Python standard library only.
"""
import argparse
import hashlib
import json
import math
import re
from decimal import Decimal, ROUND_DOWN
from pathlib import Path

MODELS = {'nmos_3p3':'nfet_03v3','pmos_3p3':'pfet_03v3',
          'nfet_03v3':'nfet_03v3','pfet_03v3':'pfet_03v3'}
D = Decimal


def logical_lines(text):
    out = []
    for raw in text.splitlines():
        line = raw.strip()
        if not line or line.startswith('*'):
            continue
        if line.startswith('+'):
            if not out:
                raise ValueError('Orphan continuation line')
            out[-1] += ' ' + line[1:].strip()
        else:
            out.append(line)
    return out


def parse(text):
    top, defs = [], {}
    body = top
    control = False
    for line in logical_lines(text):
        t = line.split()
        h = t[0].lower()
        if h == '.control':
            control = True
        elif h == '.endc':
            control = False
        elif control:
            continue
        elif h == '.subckt':
            if body is not top or len(t) < 3:
                raise ValueError('Unsupported nested or empty subcircuit: '+line)
            name = t[1].lower()
            if name in defs:
                raise ValueError('Duplicate subcircuit '+name)
            body = []
            defs[name] = ([x.lower() for x in t[2:]], body)
        elif h == '.ends':
            body = top
        elif h.startswith('.'):
            if h not in ('.end','.include','.lib','.param','.global','.options','.temp','.save','.ic','.nodeset'):
                raise ValueError('Unsupported directive: '+line)
            if h == '.global' and any(x.lower() not in ('gnd','0') for x in t[1:]):
                raise ValueError('Non-ground global nets require manual review: '+line)
        else:
            body.append(line)
    if body is not top or control:
        raise ValueError('Unclosed subcircuit or control block')
    return top, defs


def norm(n):
    return 'gnd' if n.lower() in ('0','gnd') else n.lower()


def um(s):
    m = re.fullmatch(r'([+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:e[+-]?\d+)?)([unp]?)', s.lower())
    if not m:
        raise ValueError('Expected explicit SPICE dimension, got '+s)
    return D(m[1])*{'u':D(1),'n':D('.001'),'p':D('.000001'),'':D('1e6')}[m[2]]


def dim(v):
    return format(v.normalize(),'f')+'u'


def split_width(w):
    n = int(math.ceil(w/D(10)))
    if n == 1:
        return [w]
    part = (w/n).quantize(D('.001'),rounding=ROUND_DOWN)
    parts = [part]*(n-1)+[w-part*(n-1)]
    # If rounding makes the last part larger than the limit, use 10um slices.
    if max(parts)>10:
        parts = [D(10)]*(n-1)+[w-D(10)*(n-1)]
        if parts[-1]<D('.22'):
            parts[-2]-=D('.22')-parts[-1]
            parts[-1]=D('.22')
    assert sum(parts)==w and all(D('.22')<=p<=10 for p in parts)
    return parts


def voltage(line):
    t=line.split()
    i=4 if len(t)>3 and t[3].lower()=='dc' else 3
    try:
        return float(t[i])
    except (ValueError,IndexError):
        return None


def convert(source, circuit, arch, name):
    text=source.read_text()
    top, defs=parse(text)
    expected=({'xm5':'01001','xm7':'11001'} if circuit=='opamp' else {'bpf10':'11001','bpf13':'01001'}) if arch!='original' else {}
    # Unique key pins must be created at the top-level instance connection,
    # not by changing shared voltage sources or grounded key wires.
    dc={'gnd':0.0}
    for line in top:
        t=line.split()
        if t[0][0].lower()=='v' and len(t)>=4 and norm(t[2])=='gnd':
            dc[norm(t[1])]=voltage(line)
    key_ports=[]
    keys={}
    rewritten=[]
    for line in top:
        t=line.split()
        sub=t[-1].lower()
        stem=sub.rsplit('_',1)[0]
        if t[0][0].lower()=='x' and sub in defs and stem in expected:
            if stem in keys or sub!=stem+'_'+arch:
                raise ValueError('Unexpected replacement '+sub)
            pins=defs[sub][0]
            if len(t)!=len(pins)+2:
                raise ValueError('Bad instance arity: '+line)
            bits=''
            for k in range(5):
                j=pins.index('k'+str(k))+1
                v=dc.get(norm(t[j]))
                if v not in (0.0,3.0):
                    raise ValueError('Cannot verify DC key voltage: '+line)
                bits+=str(int(v==3))
                port='key_'+stem+'_'+str(k)
                t[j]=port
                key_ports.append(port)
            if bits!=expected[stem]:
                raise ValueError(f'{stem} key {bits} != {expected[stem]}')
            keys[stem]=bits
            line=' '.join(t)
        rewritten.append(line)
    if set(keys)!=set(expected):
        raise ValueError(f'Expected replacements {expected}, found {keys}')

    devices=[]
    omitted=[]
    def walk(lines, env, scope, active):
        def node(n):
            n=norm(n)
            if n=='gnd': return n
            if n in env: return env[n]
            return scope+'__'+n if scope else n
        for line in lines:
            t=line.split(); h=t[0].lower()
            label=(scope+'__' if scope else '')+h
            model=t[5].lower() if len(t)>5 else ''
            if h.startswith(('m','x')) and model in MODELS:
                params=dict((k.lower(),v) for k,v in re.findall(r'\b([a-zA-Z_][\w]*)\s*=\s*([^\s]+)', ' '.join(t[6:])))
                if any(D(params.get(k,'1'))!=1 for k in ('nf','m')):
                    raise ValueError('Only nf=1, m=1 supported: '+line)
                w,l=um(params['w']),um(params['l'])
                if w<D('.22') or not D('.28')<=l<=10:
                    raise ValueError('Unsupported MOS dimensions: '+line)
                devices.append((label,[node(x) for x in t[1:5]],MODELS[model],w,l))
            elif h.startswith('x') and t[-1].lower() in defs:
                sub=t[-1].lower(); pins,content=defs[sub]
                if sub in active or len(t)!=len(pins)+2:
                    raise ValueError('Recursive or bad subcircuit instance: '+line)
                walk(content,dict(zip(pins,[node(x) for x in t[1:-1]])),label,active+[sub])
            elif h[0] in 'virc' and not scope:
                omitted.append(line)
            else:
                raise ValueError('Unsupported element (not silently dropped): '+line)
    walk(rewritten,{},'',[])
    expected_count=(8 if circuit=='opamp' else 16)+(68 if arch!='original' else 0)
    if len(devices)!=expected_count:
        raise ValueError(f'Expected {expected_count} MOSFETs, found {len(devices)}')
    if circuit=='bpf':
        restored=[d for d in devices if d[0]=='xm1']
        if not restored or restored[0][1][3]!='gnd' or restored[0][3:]!=(D(4),D('.28')):
            raise ValueError('BPF XM1 must be the original 4um NMOS with grounded bulk')
        if arch!='original':
            # Check the actual five analog branches independently of MOS names/order.
            desired={'bpf10': [D(x) for x in (['.844','3.578','2.734','2.534','3.578'] if arch=='vector' else ['8.8','7.2','22.4','7.8','16'])],
                     'bpf13': [D(x) for x in (['1.125','4.438','1.125','1.125','.562'] if arch=='vector' else ['3','11.25','3','2','9'])]}
            for line in rewritten:
                t=line.split(); stem=t[-1].lower().rsplit('_',1)[0]
                if stem not in desired: continue
                prefix=t[0].lower()+'__'
                widths=[d[3] for d in devices if d[0].startswith(prefix) and '__' not in d[0][len(prefix):]]
                if sorted(widths)!=sorted(desired[stem]):
                    raise ValueError(f'{stem} widths differ from verified design: {widths}')

    # Expose source-connected nets, not the voltage sources themselves. Preserve
    # distinct body-bias and logic-supply nets even if their DC values coincide.
    used={n for _,ns,_,_,_ in devices for n in ns}
    output='net2' if circuit=='opamp' else 'net12'
    if output not in used:
        raise ValueError('Expected output node absent: '+output)
    names={'gnd':'GND',output:'VOUT'}
    if circuit=='bpf':
        names['net11']='VIN'
    else:
        names.update({'net8':'VINP','net7':'VINN'})
    ports=['GND','VOUT']
    for line in omitted:
        t=line.split(); h=t[0].lower()
        if h[0] not in 'vi': continue
        for j,n in enumerate(map(norm,t[1:3])):
            if n not in used or n=='gnd': continue
            if n not in names:
                if circuit=='opamp' and h=='v1' and j==0: alias='VDD'
                elif h[0]=='i': alias='IBIAS' if j==1 else 'IBIAS_SRC'
                else: alias=h.upper()+('_NEG' if j else '')
                if alias in names.values(): alias=alias+'_'+n.upper()
                names[n]=alias
            if names[n] not in ports: ports.append(names[n])
    for n in sorted(key_ports):
        if n not in used: raise ValueError('Unused key pin: '+n)
        names[n]=n.upper(); ports.append(names[n])
    for n in names:
        if n in used and names[n] not in ports: ports.append(names[n])
    def mapped(n):
        return names.get(n,n)
    # Check that no renaming merged two nets.
    if len({mapped(n).lower() for n in used})!=len(used):
        raise ValueError('Port alias collision')
    rows=['* MOS-only layout core; external testbench and capacitors omitted',
          '* Source: '+str(source), '.subckt '+name+' '+' '.join(ports)]
    splits=[]; physical=0
    for label,ns,model,w,l in devices:
        parts=split_width(w)
        if len(parts)>1:
            splits.append({'device':label,'original_um':str(w),'parts_um':[str(p) for p in parts]})
        for i,p in enumerate(parts,1):
            physical+=1
            rows.append(f'XM{physical} '+' '.join(mapped(n) for n in ns)+f' {model} W={dim(p)} L={dim(l)} nf=1')
    rows.append('.ends '+name)
    body_nets={model:sorted({mapped(ns[3]) for _,ns,m,_,_ in devices if m==model}) for model in sorted(MODELS.values())}
    report={'source':str(source),'source_sha256':hashlib.sha256(text.encode()).hexdigest(),
            'schematic_mos':len(devices),'layout_mos':physical,'total_width_um':str(sum(d[3] for d in devices)),
            'keys':keys,'ports':ports,'body_nets':body_nets,'splits':splits,'omitted':omitted,
            'note':'MOS-only area estimate; width splitting changes diffusion/parasitics; no body nets merged.'}
    return '\n'.join(rows)+'\n',report


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',type=Path,default=Path.home()/'analog_ic')
    p.add_argument('--out',type=Path)
    p.add_argument('--only',choices=['opamp','bpf','all'],default='all')
    args=p.parse_args(); root=args.root.resolve()
    out=(args.out or root/'layout_comparison'/'mos_cores').resolve()
    sim=root/'bpf'/'simulation'
    jobs=[('opamp','original',root/'opamp'/'simulation'/'opamp_optimized.spice'),
          ('opamp','vector',sim/'opamp_vector_calibrated.spice'),('opamp','mesh',sim/'opamp_mesh_calibrated.spice'),
          ('bpf','original',sim/'bpf_original.spice'),('bpf','vector',sim/'bpf_vector_calibrated.spice'),('bpf','mesh',sim/'bpf_mesh_calibrated.spice')]
    if out.exists() and any(out.iterdir()):
        p.error(f'{out} is not empty; choose a new --out to preserve existing outputs')
    out.mkdir(parents=True,exist_ok=True)
    reports={}; failures={}
    for circuit,arch,source in jobs:
        if args.only not in ('all',circuit): continue
        name=f'{circuit}_{arch}_core'
        try:
            result,report=convert(source,circuit,arch,name)
            (out/(name+'.spice')).write_text(result)
            reports[name]=report
            print(f'{name}: {report["schematic_mos"]} schematic MOS -> {report["layout_mos"]} layout MOS; width={report["total_width_um"]} um; ports={report["ports"]}')
            print('  Body nets:',report['body_nets'])
        except (ValueError,KeyError,OSError,ArithmeticError) as exc:
            failures[name]=str(exc); print(f'ERROR {name}: {exc}')
    (out/'conversion_report.json').write_text(json.dumps({'designs':reports,'failures':failures},indent=2)+'\n')
    print('Output:',out)
    if failures: raise SystemExit(1)

if __name__=='__main__': main()
