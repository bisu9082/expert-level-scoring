"""Expert accuracy in 13 consecutive OPCW proficiency tests (46-58) under four definitions. Pooled only: no trend, region or experience analysis."""
import csv,random,collections
rows=[dict(r,n=int(r['n_spike']),rep=int(r['reported']),sc=int(r['scored'])) for r in csv.DictReader(open('data/opcw_pt.csv'))]
def est(R):
    N=sum(r['n'] for r in R); return dict(reported=sum(r['rep'] for r in R)/N,scored=sum(r['sc'] for r in R)/N,scored_FP0=sum(0 if r['rating']=='F' else r['sc'] for r in R)/N,all_scored=sum(r['sc']==r['n'] for r in R)/len(R),all_correct=sum(r['rating']=='A' for r in R)/len(R))
p=lambda R:{k:round(100*v,1) for k,v in est(R).items()}
assert all((r['rating']=='A')==(r['sc']==r['n'] and r['rating']!='F') for r in rows)
print('POOLED',len(rows),'lab-tests',sum(r['n'] for r in rows),'items',p(rows))
L=collections.defaultdict(list); [L[r['lab']].append(r) for r in rows]; random.seed(1); ks=list(L); B=[est([r for k in random.choices(ks,k=len(ks)) for r in L[k]]) for _ in range(5000)]
for k in B[0]: v=sorted(b[k] for b in B); print('  lab-cluster 95% CI',k,round(100*v[125],1),round(100*v[4874],1))
print('labs',len(L))
late=[dict(n=n,rep=0,sc=0,rating='F*') for n in (6,7,8,7)]
print('late or missing reports counted as misses',len(rows)+4,p(rows+late))
# The paper also reports the four figures without the six results of the authors' institute; laboratories are not named here, so that line is not reproduced.
print('four pilot tests only',p([r for r in rows if r['round'] in ('46','50','52','57')]))
print('test 50 row with 5 read as 2',round(100*(sum(r['rep'] for r in rows)-3)/sum(r['n'] for r in rows),1))
import statistics
per=[p([r for r in rows if r['round']==q])['reported']-p([r for r in rows if r['round']==q])['all_correct'] for q in sorted({r['round'] for r in rows})]
print('reported minus all_correct, range over tests',round(min(per),1),round(max(per),1))
