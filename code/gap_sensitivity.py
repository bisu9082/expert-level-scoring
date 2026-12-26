"""AI minus human accuracy in published comparisons, under every alternative setting for which the papers print both scores.
Also: how many tasks separate the two sides, what removing one task could do, and equivalence of SECS by expert group and margin."""
import csv,math,itertools,statistics as st,collections
from scipy.stats import t as T
R=list(csv.DictReader(open('data/gap_scores.csv'))); G=collections.OrderedDict()
for r in R: G.setdefault(r['paper'],[]).append((r['setting'],float(r['ai']),float(r['human']),int(r['n_tasks'] or 0),r['headline']=='1'))
print('GAPS (AI minus human, points; in brackets, tasks)')
for p,L in G.items():
    g=[a-h for _,a,h,_,_ in L]; k='sign changes' if min(g)<-.005 and max(g)>.005 else 'same side or level'
    print(f'{p:14s} {k:19s} range {min(g):+.2f} to {max(g):+.2f} width {max(g)-min(g):.2f} |',', '.join(f'{s} {a-h:+.2f}'+(f' [{(a-h)*n/100:+.2f}]' if n else '') for s,a,h,n,_ in L))
def rng(M,H,n,m=1): return 100*(max(M-m,0)-min(H,n-m))/(n-m),100*(min(M,n-m)-max(H-m,0))/(n-m)
print('\nREMOVAL of m tasks with unknown answers: possible gap')
for p in ('Multimodal LM','31P NMR AI','SECS'):
    for s,a,h,n,_ in G[p]:
        if p=='SECS' and s!='all six': continue
        M,H=a*n/100,h*n/100; need=next((m for m in range(1,n) if (rng(M,H,n,m)[0]<-1e-9 if M>H else rng(M,H,n,m)[1]>1e-9)),None)
        print(f'{p} {s} reported {a-h:+.2f} | one removed {rng(M,H,n)[0]:+.2f} to {rng(M,H,n)[1]:+.2f} | smallest number that could reverse the order {need}')
print('\nNMR AGENT, 15 molecules, human score if none / all three had solved the removed molecule')
hits={'Top-1':30,'Top-2':37,'Top-5':38}
for name,A in (('best agent',(71.11,75.56,77.78)),('second agent',(66.67,71.11,71.11))):
    for (k,h),a in zip(hits.items(),A): print(f'{name} {k} agent {a:.2f} humans {100*h/45:.2f} or {100*(h-3)/45:.2f} gap {a-100*h/45:+.2f} to {a-100*(h-3)/45:+.2f}')
S=[('postdoc',9),('postdoc',8),('not stated',5),('PhD student',4),('PhD student',3),('PhD student',2)]; M=30
grp={'all six':[9,8,5,4,3,2],'over five years (3)':[9,8,4],'postdocs (2)':[9,8],'PhD students (3)':[4,3,2]}
print('\nSECS equivalence, model score fixed, people vary (one-sample t, two one-sided tests)')
for k,v in grp.items():
    v=[5*x for x in v]; n=len(v); d=M-st.mean(v); se=st.stdev(v)/math.sqrt(n); q=T.ppf(.95,n-1)
    print(f'{k:20s} gap {d:+.2f} 90% CI {d-q*se:.2f} to {d+q*se:.2f} equivalence threshold {abs(d)+q*se:.2f} |',' '.join(f'{m}:{max(T.sf((d+m)/se,n-1),T.sf((m-d)/se,n-1)):.4f}' for m in (5,10,15,20,25)))
for r in (2,3):
    C=[M-5*st.mean(x) for x in itertools.combinations([s for _,s in S],r)]; print(f'panels of {r} drawn from the six: {len(C)}, model ahead {sum(c>1e-9 for c in C)}, level {sum(abs(c)<1e-9 for c in C)}, behind {sum(c<-1e-9 for c in C)}; gap {min(C):+.1f} to {max(C):+.1f}')

print('\nALL PANELS drawn from the six chemists; equivalence as above. Subsets overlap, so shares are no estimates for other experts.')
out=[]
for r in range(2,7):
    P=list(itertools.combinations([s for _,s in S],r)); g=[M-5*st.mean(x) for x in P]
    def pv(x,m): d=M-5*st.mean(x); se=5*st.stdev(x)/math.sqrt(r); return max(T.sf((d+m)/se,r-1),T.sf((m-d)/se,r-1))
    p15,p20=[pv(x,15)<.05 for x in P],[pv(x,20)<.05 for x in P]; out+=[(r,'-'.join(map(str,x)),f'{d:.4f}',int(a),int(b)) for x,d,a,b in zip(P,g,p15,p20)]
    print(f'size {r}: {len(P)} panels, model ahead {sum(d>1e-9 for d in g)}, level {sum(abs(d)<1e-9 for d in g)}, behind {sum(d<-1e-9 for d in g)}; pass at 15 {sum(p15)}, at 20 {sum(p20)}; gap {min(g):+.1f} to {max(g):+.1f}')
w=csv.writer(open('data/secs_panels.csv','w',newline='')); w.writerow(['size','scores','gap','pass_15','pass_20']); w.writerows(out)
print('\nNMR AGENT Top-1, by number of the three chemists who had solved the removed molecule')
for h in range(4): d=71.11-100*(30-h)/45; print(f'solved by {h}: people {100*(30-h)/45:.2f} gap {d:+.2f} tasks {d*.15:.2f}')
print('\nMODEL VERSIONS, gap at Top-1, Top-2, Top-5')
for n,v,h in (('Multimodal LM fine-tuned',(46.25,56.25,75.00),(62.5,77.08,79.17)),('Multimodal LM + 600 samples',(56.25,65.00,77.50),(62.5,77.08,79.17)),('NMR agent gpt-5.4',(66.67,71.11,71.11),(66.67,82.21,84.45)),('NMR agent qwen3.5-122b',(35.56,37.78,44.44),(66.67,82.21,84.45))): print(f'{n}:',' '.join(f'{a-b:+.2f}' for a,b in zip(v,h)))
