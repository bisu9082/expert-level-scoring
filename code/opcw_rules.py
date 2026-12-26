"""OPCW tests 46 to 58: effect of the evidence rule and of the false-positive rule, by chemical and by laboratory."""
import csv
R=[dict(r,n=int(r['n_spike']),rep=int(r['reported']),sc=int(r['scored'])) for r in csv.DictReader(open('data/opcw_pt.csv'))]; N=sum(r['n'] for r in R); L=len(R); P=lambda x:100*x
s={'reported':P(sum(r['rep'] for r in R)/N),'scored':P(sum(r['sc'] for r in R)/N),'scored, FP penalised':P(sum(r['sc'] for r in R if r['rating']!='F')/N)}
l={'reported':P(sum(r['rep']==r['n'] for r in R)/L),'scored':P(sum(r['sc']==r['n'] for r in R)/L),'scored, FP penalised':P(sum(r['sc']==r['n'] and r['rating']!='F' for r in R)/L)}
for k in s: print('OPCW',k,f'chemical {s[k]:.1f} laboratory {l[k]:.1f}')
a,b,c=s; print(f'OPCW evidence rule: chemical {s[b]-s[a]:+.1f} laboratory {l[b]-l[a]:+.1f} ratio {(l[b]-l[a])/(s[b]-s[a]):.1f}'); print(f'OPCW false positive: chemical {s[c]-s[b]:+.1f} laboratory {l[c]-l[b]:+.1f} ratio {(l[c]-l[b])/(s[c]-s[b]):.1f}')
F=[r for r in R if r['rating']=='F']; print('results rated F',len(F),'of these complete',sum(r['sc']==r['n'] for r in F))
