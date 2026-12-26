"""UNODC: every combination of four rules, seven rounds. Input data/ice_status.csv (one row per laboratory and target; rebuilt from the public reports, not redistributed)."""
import csv,itertools,collections,sys
import numpy as np
R=collections.defaultdict(list); [R[r['round']].append(r) for r in csv.DictReader(open('data/ice_status.csv'))]
UN,ISO,NR,FP=('substance','laboratory'),('exact','positional','formula'),('miss','excluded'),('ignored','penalised'); fpc=dict(exact='fp_exact',positional='fp_if_positional_ok',formula='fp_if_formula_ok')
def arr(rows,iso,nr,fpp):
    L=sorted({r['lab'] for r in rows}); T=sorted({(r['sample'],r['target']) for r in rows}); li={l:i for i,l in enumerate(L)}; ti={t:i for i,t in enumerate(T)}
    ok=np.zeros((len(L),len(T))); inc=np.ones_like(ok); f=np.zeros_like(ok); lv={'none':0,'formula':1,'positional':2}; need={'exact':3,'positional':2,'formula':1}[iso]
    for r in rows:
        i,j=li[r['lab']],ti[r['sample'],r['target']]; c=r['status']=='found' or lv[r['isomer_level']]>=need; ok[i,j]=c; f[i,j]=int(r[fpc[iso]])
        if nr=='excluded' and r['status']=='not run' and not c: inc[i,j]=0
    return ok,inc,f
def value(A,unit,fpp,W=None):
    ok,inc,f=A; W=np.ones((1,len(ok))) if W is None else W
    if unit=='substance': g=ok*inc*((f==0) if fpp=='penalised' else 1); return W@g.sum(1)/(W@inc.sum(1))
    use=inc.sum(1)>0; g=((ok*inc).sum(1)==inc.sum(1))&use&((f.sum(1)==0) if fpp=='penalised' else True); return W@g.astype(float)/(W@use.astype(float))
rng=np.random.default_rng(1); V={}; out=[]
for q in R:
    n=len({r['lab'] for r in R[q]}); W=rng.multinomial(n,[1/n]*n,size=5000).astype(float)
    for iso,nr in itertools.product(ISO,NR):
        A=arr(R[q],iso,nr,None)
        for u,p in itertools.product(UN,FP): V[q,u,iso,nr,p]=(float(100*value(A,u,p)[0]),100*value(A,u,p,W))
        for u,p in itertools.product(UN,FP): b=V[q,u,iso,nr,p]; out.append([q,n,u,iso,nr,p,f'{b[0]:.6f}',*(f'{x:.6f}' for x in np.percentile(b[1],[2.5,97.5]))])
w=csv.writer(open('data/rule_combinations.csv','w',newline='')); w.writerow('round,labs,unit,isomer,not_run,false_positive,pct,lo,hi'.split(',')); w.writerows(out)
MAP=[('item','substance','exact','miss','ignored'),('item, ANP out','substance','exact','excluded','ignored'),('item, FP=0','substance','exact','miss','penalised'),('lab all','laboratory','exact','miss','ignored'),('lab all, no FP','laboratory','exact','miss','penalised'),('lab all, isomer ok','laboratory','positional','miss','ignored'),('lab all, same formula','laboratory','formula','miss','ignored')]
w=csv.writer(open('data/unodc_estimates.csv','w',newline='')); w.writerow('round,labs,definition,pct,lo,hi'.split(','))  # the only source of UNODC values and intervals in figures, tables and text
for q in R:
    for d,*k in MAP: w.writerow(next([o[0],o[1],d,*o[6:]] for o in out if o[0]==q and o[2:6]==k))
w=csv.writer(open('data/unodc_expected.csv','w',newline='')); w.writerow('round,targets,expected_if_independent'.split(','))
for q in R:
    T=collections.defaultdict(list); [T[r['sample'],r['target']].append(r['status']=='found') for r in R[q]]; w.writerow([q,len(T),f'{100*np.prod([np.mean(v) for v in T.values()]):.6f}'])
base=dict(iso='exact',nr='miss',p='ignored')
def eff(q,u,**c):
    a=V[(q,u)+tuple({**base,**c}.values())]; b=V[(q,u)+tuple(base.values())]; d=a[1]-b[1]; return a[0]-b[0],*np.percentile(d,[2.5,97.5])
print('EFFECT of one rule at each unit, points [95% bootstrap interval]; ratio laboratory/substance')
for name,c in (('not run excluded',dict(nr='excluded')),('false positive penalised',dict(p='penalised')),('positional isomer accepted',dict(iso='positional')),('same formula accepted',dict(iso='formula'))):
    for q in R:
        s,l=eff(q,'substance',**c),eff(q,'laboratory',**c); print(f'{name:26s} {q} substance {s[0]:+.2f} [{s[1]:.2f}, {s[2]:.2f}] laboratory {l[0]:+.2f} [{l[1]:.2f}, {l[2]:.2f}]'+(f' ratio {l[0]/s[0]:.1f}' if abs(s[0])>1e-9 else ''))
print('\nUNIT laboratory minus substance'); [print(q,f"{V[(q,'laboratory')+tuple(base.values())][0]-V[(q,'substance')+tuple(base.values())][0]:+.3f}") for q in R]
print('\nSPREAD over the 16 combinations (exact or positional)')
for q in R:
    x={k[1:]:v[0] for k,v in V.items() if k[0]==q and k[2]!='formula'}; hi=max(x,key=x.get); lo=min(x,key=x.get); print(q,len(x),f'{x[lo]:.1f} to {x[hi]:.1f} spread {x[hi]-x[lo]:.1f} | lowest {lo} | highest {hi}')
print('\n2025-1, all combinations'); [print(' '.join(k[1:]),f'{v[0]:.1f}') for k,v in V.items() if k[0]=='2025-1' and k[2]!='formula']
print('\nRANK of 2025-1 among seven rounds, by combination'); c=collections.Counter()
for k in {k[1:] for k in V}: 
    if k[1]!='formula': c[k[0],k[1],1+sum(V[(q,)+k][0]>V[('2025-1',)+k][0]+1e-9 for q in R)]+=1
print(dict(sorted(c.items())))
