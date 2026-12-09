#!/usr/bin/env python3
"""Exhaustive fixed-bias key test for the two 5-bit replacement blocks.
No third-party Python dependencies. See --help. The input netlist is never edited.
"""
import argparse, csv, hashlib, itertools, json, math, re, shutil, subprocess, tempfile
from pathlib import Path
from collections import Counter

NUM = r'[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?'
RES = ('residual_pp','residual_left','residual_right')
BPF = ('peak_gain','center_freq','bandwidth','power','quality_factor',*RES)
OP = ('gain_vv','unity_freq','power','vout_dc')
REF = {'bpf':dict(peak_gain=21.2182,center_freq=2226730000.,bandwidth=63537000.,power=.008299896),
       'opamp':dict(gain_vv=10**(60.67/20),unity_freq=22.7419e6,power=89.03e-6,vout_dc=1.7715)}
BLOCKS = {'bpf':(('bpf10','11001'),('bpf13','01001')),
          'opamp':(('xm5','01001'),('xm7','11001'))}
CONTROL = re.compile(r'(?ims)^\s*\.control\b[^\n]*\n.*?^\s*\.endc\b[^\n]*')


def circuit_lines(source):
    """Yield top-level component lines; Xschem uses commented top-level .subckt/.ends."""
    depth=0; control=False
    for i,line in enumerate(source.splitlines()):
        t=line.split()
        if not t or t[0].startswith('*'): continue
        h=t[0].lower()
        if h=='.control': control=True; continue
        if h=='.endc': control=False; continue
        if control: continue
        if h=='.subckt': depth+=1; continue
        if h=='.ends': depth-=1; continue
        if depth==0: yield i,t


def discover(source, kind, arch):
    defs={}
    for line in source.splitlines():
        t=line.lower().split()
        if len(t)>2 and t[0]=='.subckt': defs[t[1]]=t[2:]
    top=list(circuit_lines(source)); found=[]
    # Resolve explicit ground-referenced DC supplies; confirm original key wiring.
    rails={'0':0.,'gnd':0.}
    for _,t in top:
        if t[0].lower().startswith('v') and len(t)>=4 and t[2].lower() in ('0','gnd'):
            try: rails[t[1].lower()]=float(t[4] if t[3].lower()=='dc' else t[3])
            except (ValueError,IndexError): pass
    for prefix,correct in BLOCKS[kind]:
        name=prefix+'_'+arch
        matches=[(i,t) for i,t in top if t[0].lower().startswith('x') and t[-1].lower()==name]
        if len(matches)!=1 or name not in defs: raise ValueError(f'Expected exactly one top-level {name} instance and definition; found {len(matches)}. Check netlist.')
        i,t=matches[0]; pins=defs[name]
        if len(t)!=len(pins)+2: raise ValueError(f'Unsupported instance format: {t}')
        indices=[pins.index(f'k{k}')+1 for k in range(5)]
        vals=[rails.get(t[j].lower()) for j in indices]
        if any(v is None for v in vals) or any(abs(v-3*int(b))>1e-6 for v,b in zip(vals,correct)):
            raise ValueError(f'{name} original key voltages {vals} do not match {correct}; correct source netlist first.')
        found.append((i,indices,name,correct))
    return found


def set_key(source, found, key):
    lines=source.splitlines(); additions=[]
    if any(re.search(r'(?i)\bktest_(?:v|n)\d+\b',line) for line in lines):
        raise ValueError('Reserved ktest_ identifiers already exist')
    for block,(i,indices,_,_) in enumerate(found):
        t=lines[i].split()
        for k,j in enumerate(indices):
            n=block*5+k; node=f'ktest_n{n}'
            t[j]=node
            additions.append(f'Vktest_v{n} {node} 0 DC {3*int(key[n])}')
        lines[i]=' '.join(t)
    # Insert after the top-level instance, not into any subcircuit/control block.
    at=max(x[0] for x in found)+1
    lines[at:at]=additions
    return '\n'.join(lines)+'\n'


def control(source, kind, full, nodes):
    if kind=='bpf':
        m=CONTROL.search(source)
        if not m or len(CONTROL.findall(source))!=1: raise ValueError('Expected one BPF measurement control block')
        c=m.group()
        if re.search(r'(?im)^\s*(alter|alterparam|plot|reset|run)\b',c): raise ValueError('Use the batch measurement control block, without alter/plot/reset/run')
        if not re.search(r'(?im)^\s*tran\s+',c): raise ValueError('BPF control block lacks transient analysis')
        if not full:
            c=re.split(r'(?im)^\s*tran\s+',c,maxsplit=1)[0]+'\nquit\n.endc'
        return source[:m.start()]+c+source[m.end():]
    out,plus,minus=nodes
    # Report power drawn from explicit DC voltage sources, excluding input and key sources.
    # Key gates are insulated; key-source currents are not used as performance criteria.
    terms=[]
    for _,t in circuit_lines(source):
        if not t[0].lower().startswith('v') or t[1].lower() in (plus.lower(),minus.lower()) or len(t)<4: continue
        if t[0].lower().startswith('vktest_'): continue
        try: v=float(t[4] if t[3].lower()=='dc' else t[3])
        except (IndexError,ValueError): continue
        if len(t)!=(5 if t[3].lower()=='dc' else 4): continue
        terms.append(f'({-v:.12g})*i({t[0]})')
    if not terms: raise ValueError('No explicit DC supply sources found')
    c=f'''\n.control
op
let power = {'+'.join(terms)}
let vout_dc = v({out})
print power vout_dc
ac dec 100 10 1e9
let differential_gain = v({out})/(v({plus})-v({minus}))
let gain_mag = mag(differential_gain)
let gain_db = db(differential_gain)
meas ac gain_vv FIND gain_mag AT=10
meas ac unity_freq WHEN gain_db=0 FALL=1
quit
.endc\n'''
    if CONTROL.search(source): return CONTROL.sub(lambda _:c,source,count=1)
    m=re.search(r'(?im)^\s*\.end\s*$',source)
    if not m: raise ValueError('No .end found')
    return source[:m.start()]+c+source[m.start():]


def measurements(log,kind):
    d={}
    for name in BPF if kind=='bpf' else OP:
        m=re.search(rf'(?im)^\s*{name}\s*=\s*({NUM})(?=\s|$)',log)
        if m and math.isfinite(float(m[1])): d[name]=float(m[1])
    return d


def simulate(text, kind, full, nodes, source_dir, timeout, logpath):
    with tempfile.TemporaryDirectory(prefix='keytest_') as tmp:
        path=Path(tmp)/'trial.spice'; path.write_text(control(text,kind,full,nodes))
        try:
            p=subprocess.run(['ngspice','-b',str(path)],cwd=source_dir,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,timeout=timeout)
            log=p.stdout; rc=p.returncode
        except subprocess.TimeoutExpired as e:
            log=e.stdout or ''; log=log.decode(errors='replace') if isinstance(log,bytes) else log
            logpath.write_text(log); return {},'timeout'
        logpath.write_text(log)
        d=measurements(log,kind)
        if rc or re.search(r'(?im)^\s*(fatal error:|error on line|doAnalyses:|.*simulation\(s\) aborted)',log): return d,'sim_error'
        return d,''


def checks(d,ref,kind,gt,ft):
    if kind=='bpf':
        pairs=[('peak_gain',lambda v,r:20*math.log10(1-gt)<=v-r<=20*math.log10(1+gt)),
               ('center_freq',lambda v,r:(1-ft)*r<=v<=(1+ft)*r),
               ('bandwidth',lambda v,r:.8*r<=v<=1.2*r),('power',lambda v,r:0<v<=1.2*r)]
    else:
        pairs=[('gain_vv',lambda v,r:(1-gt)*r<=v<=(1+gt)*r),('unity_freq',lambda v,r:(1-ft)*r<=v<=(1+ft)*r)]
    vals=[fn(d[k],ref[k]) if k in d and k in ref else None for k,fn in pairs]
    if False in vals: return 'reject'
    return 'unresolved' if None in vals else 'match'


def classify(d,ref,kind,gt,ft,full):
    result=checks(d,ref,kind,gt,ft)
    if result!='match' or kind!='bpf': return result
    if not full or any(k not in d for k in RES): return 'unresolved'
    return 'match' if all(0<=d[k]<1e-6 for k in RES) else 'unsettled'


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('kind',choices=['opamp','bpf']); p.add_argument('architecture',choices=['vector','mesh']); p.add_argument('netlist',type=Path)
    p.add_argument('--original',type=Path,help='Optional original netlist to remeasure baseline; otherwise uses recorded baseline')
    p.add_argument('--out',type=Path,help='New output directory (existing directories refused)')
    p.add_argument('--limit',type=int,default=1024,help='Number of keys including correct key; default all. Start with 11 for single-bit flips.')
    p.add_argument('--full-transient',action='store_true',help='Run transient for every BPF key instead of AC screening')
    p.add_argument('--opamp-nodes',nargs=3,default=['net2','net8','net7'],metavar=('OUT','INP','INN'))
    p.add_argument('--gain-tol',type=float,default=.05); p.add_argument('--freq-tol',type=float,default=.05)
    p.add_argument('--timeout',type=float,default=180,help='Seconds per simulation; timeouts counted as unresolved')
    a=p.parse_args(); kind=a.kind; arch=a.architecture; src=a.netlist.resolve()
    if not 1<=a.limit<=1024 or not 0<a.gain_tol<1 or not 0<a.freq_tol<1 or a.timeout<=0: p.error('Invalid limit, tolerance or timeout')
    if not shutil.which('ngspice'): p.error('ngspice not on PATH')
    source=src.read_text(); found=discover(source,kind,arch); correct=''.join(x[3] for x in found)
    dest=(a.out or src.parent/f'keytest_{kind}_{arch}_{a.limit}').resolve(); dest.mkdir(parents=True,exist_ok=False)
    logs=dest/'logs'; logs.mkdir(); base=REF[kind].copy()
    def run(text,full,label,dir_=src.parent): return simulate(text,kind,full,a.opamp_nodes,dir_,a.timeout,logs/(label+'.log'))
    required=BPF if kind=='bpf' else OP
    def validate(d,err,label):
        missing=set(required)-d.keys()
        if err or missing: raise SystemExit(f'{label} failed: {err}, missing {sorted(missing)}. See logs in {dest}; no sweep started.')
        if kind=='bpf' and not all(0<=d[k]<1e-6 for k in RES): raise SystemExit(f'{label} did not settle; no sweep started.')
    if a.original:
        original=a.original.resolve(); base,err=run(original.read_text(),True,'original',original.parent); validate(base,err,'Original reference')
    native,err=run(source,True,'native_correct'); validate(native,err,'Native correct key')
    keyed=set_key(source,found,correct); ref,err=run(keyed,True,'keyed_correct'); validate(ref,err,'Rewired correct key')
    for k in required:
        if not math.isclose(native[k],ref[k],rel_tol=.002,abs_tol=1e-8 if k in RES else 1e-12):
            raise SystemExit(f'Correct-key rewiring changed {k}: {native[k]} -> {ref[k]}; inspect logs before sweeping.')
    (dest/'correct_key.spice').write_text(keyed)
    meta=dict(kind=kind,architecture=arch,source=str(src),source_sha256=hashlib.sha256(source.encode()).hexdigest(),correct_key=correct,blocks=[x[2] for x in found],original_reference=base,correct_reference=ref,gain_tol=a.gain_tol,freq_tol=a.freq_tol,full_transient=a.full_transient,opamp_nodes=a.opamp_nodes,limit=a.limit,original_source=str(a.original) if a.original else 'recorded baseline')
    (dest/'references.json').write_text(json.dumps(meta,indent=2))
    print('Original reference:',base,'\nCorrect-key reference:',ref,'\nKey order:',meta['blocks'],correct,flush=True)
    # Hamming-distance order ensures an 11-key pilot covers all ten one-bit errors.
    keys=sorted((''.join(x) for x in itertools.product('01',repeat=10)),key=lambda k:(sum(x!=y for x,y in zip(k,correct)),k))[:a.limit]
    fields=['key','key_a','key_b','is_correct','hamming_distance','analysis','status_original','status_correct','error',*required]
    counts=Counter(); wrong=Counter(); done=0
    with (dest/'results.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields); writer.writeheader()
        for i,key in enumerate(keys,1):
            full=kind=='opamp' or a.full_transient or key==correct
            if key==correct: d,err=ref,''
            else:
                text=set_key(source,found,key); d,err=run(text,full,key+('_full' if full else '_ac'))
                if kind=='bpf' and not full and not err and any(checks(d,r,kind,a.gain_tol,a.freq_tol)=='match' for r in (base,ref)):
                    full=True; d,err=run(text,True,key+'_full')
            statuses=['unresolved']*2 if err else [classify(d,r,kind,a.gain_tol,a.freq_tol,full) for r in (base,ref)]
            row=dict(key=key,key_a=key[:5],key_b=key[5:],is_correct=key==correct,hamming_distance=sum(x!=y for x,y in zip(key,correct)),analysis='full' if full else 'ac_screen',status_original=statuses[0],status_correct=statuses[1],error=err,**d)
            writer.writerow(row); f.flush(); done+=1
            for label,status in zip(('original','correct'),statuses):
                counts[label+':'+status]+=1
                if key!=correct: wrong[label+':'+status]+=1
            if i<=11 or i%25==0 or i==len(keys): print(f'{i}/{len(keys)} {key} {row["analysis"]}: original={statuses[0]}, correct={statuses[1]} {err}',flush=True)
            (dest/'summary.json').write_text(json.dumps(dict(keys_tested=done,complete=done==1024,counts=dict(counts),incorrect_only=dict(wrong)),indent=2))
    print('Incorrect-key counts:',dict(wrong),'\nResults:',dest,flush=True)

if __name__=='__main__': main()
