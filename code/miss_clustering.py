"""Do misses gather in fewer laboratories than chance? Permutation test per UNODC round, plus all rounds together.
Within each target the misses are dealt to laboratories at random; the statistic is the share of laboratories with every target found.
Run from the repository root. Input: number of laboratories that missed each target, data/ice_rounds_misses.csv."""
import csv,random,collections,sys
f=sys.argv[1] if len(sys.argv)>1 else 'data/ice_rounds_misses.csv'
M=collections.defaultdict(dict); N={}
for r in csv.DictReader(open(f)): M[r['round']][r['target']]=int(r['missed']); N[r['round']]=(int(r['labs']),int(r['complete']))
random.seed(1); K=20000; tot=[0]*K; obs=0
print('round labs complete expected p(one-sided)')
for q in M:
    n,c=N[q]; ge=0; s=0
    for k in range(K):
        h=set()
        for m in M[q].values(): h.update(random.sample(range(n),m))
        x=n-len(h); s+=x; tot[k]+=x; ge+=x>=c
    obs+=c; print(q,n,c,round(s/K,1),(ge+1)/(K+1))
print('all rounds',sum(v[0] for v in N.values()),obs,round(sum(tot)/K,1),(sum(t>=obs for t in tot)+1)/(K+1))
