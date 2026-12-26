"""LC-HRMS, common extract sent to 12 participants (Ref provided). Extra = reported compounds that were not spiked
(read from Fig. S22, +-1; may include genuine contaminants, so precision is a lower bound)."""
import csv,sys,random,collections
R=[r for r in csv.DictReader(open(sys.argv[1])) if r['method']=='LC']
D=collections.defaultdict(dict)
for r in R: D[r['prep'],r['participant']][r['type']]=int(r['found'])
extra=dict(zip('A B C D E F I K L M N O'.split(),[9,8,4,3,27,4,16,13,185,4,7,17]))
S=[dict(D['Ref (provided)',l],l=l,x=extra[l]) for l in extra]
m=lambda v:sum(v)/len(v)
def est(S): 
    t=[s['known']+s['unknown'] for s in S]
    return {'A recall, 5 disclosed compounds':m([s['known']/5 for s in S]),'B recall, 27 undisclosed':m([s['unknown']/27 for s in S]),
     'C recall, all 32':m([x/32 for x in t]),'D recall, 26 found by at least one participant':m([x/26 for x in t]),
     'E precision, mean over labs (lower bound)':m([x/(x+s['x']) for x,s in zip(t,S)]),'F lab, all 32 found':m([x==32 for x in t])}
e=est(S); random.seed(1); B=[est(random.choices(S,k=len(S))) for _ in range(5000)]
for k in e: v=sorted(b[k] for b in B); print(f'{k:48s}{100*e[k]:6.1f} [{100*v[125]:.1f}, {100*v[4874]:.1f}]')
t=sorted((s['known']+s['unknown'],s['l']) for s in S); print('range',t[0],t[-1])
