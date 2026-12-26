"""Lab-level outcomes from the reports' own false-negative and not-performed lists; seven rounds, same definitions."""
import csv,re,random,collections,json,statistics as st
A=[('2022-1',1,'Cocaine'),('2022-1',2,'MDMA'),('2022-1',3,'MDPV'),('2022-1',4,'Fentanyl'),('2022-1',4,'Heroin'),('2022-2',1,'Metamfetamine'),('2022-2',2,'Heroin'),('2022-2',3,'delta-9-THC'),('2022-2',4,'Etizolam'),
('2023-1',1,'Cocaine'),('2023-1',2,'Metamfetamine'),('2023-1',3,'Ketamine'),('2023-1',4,'Ethylnorpentylone'),('2023-2',1,'Heroin'),('2023-2',2,'MDMA'),('2023-2',2,'Ketamine'),('2023-2',3,'Lidocaine'),('2023-2',3,'Procaine'),('2023-2',4,'Amfetamine'),
('2024-1',1,'Metamfetamine'),('2024-1',1,'Ketamine'),('2024-1',2,'Cocaine'),('2024-1',3,'Etizolam'),('2024-1',4,'Methylenedioxypyrovalerone'),('2024-2',1,'MDMA'),('2024-2',2,'Heroin'),('2024-2',3,'Ethylnorpentylone'),('2024-2',4,'Alprazolam'),
('2025-1',1,'Cocaine'),('2025-1',2,'MDMA'),('2025-1',3,'Heroin'),('2025-1',3,'Fentanyl'),('2025-1',4,'3-MMC')]
OFF={('2022-1',1):[(0,0)],('2022-1',2):[(2,2)],('2022-1',3):[(1,5)],('2022-1',4):[(13,12),(3,2)],('2022-2',1):[(0,0)],('2022-2',2):[(0,3)],('2022-2',3):[(1,3)],('2022-2',4):[(9,8)],('2023-1',1):[(0,0)],('2023-1',2):[(0,0)],('2023-1',3):[(3,1)],('2023-1',4):[(13,10)],
('2023-2',1):[(2,0)],('2023-2',2):[(5,0),(6,0)],('2023-2',3):[(4,3),(1,1)],('2023-2',4):[(13,1)],('2024-1',1):[(3,1),(3,1)],('2024-1',2):[(0,0)],('2024-1',3):[(7,9)],('2024-1',4):[(5,2)],('2024-2',1):[(2,0)],('2024-2',2):[(3,0)],('2024-2',3):[(5,3)],('2024-2',4):[(15,3)],('2025-1',1):[(1,0)],('2025-1',2):[(3,0)],('2025-1',3):[(4,0),(12,0)],('2025-1',4):[(50,9)]}
N={'2022-1':228,'2022-2':199,'2023-1':257,'2023-2':209,'2024-1':254,'2024-2':230,'2025-1':294}; OVERALL={'2022-1':87,'2022-2':89,'2023-1':91,'2023-2':88,'2024-1':91,'2024-2':90,'2025-1':77}
U=collections.defaultdict(set); ann={}
for r in csv.DictReader(open('ice_all_marks.csv',encoding='utf-8')): U[r['round']].add(r['lab']); ann[r['round'],int(r['sample']),r['lab'],r['target']]=r['result']
fp=collections.defaultdict(set); iso=set()
for r in csv.DictReader(open('ice_all_fp_coded.csv',encoding='utf-8')):
    fp[r['round'],r['lab']].add(int(r['sample']))
    if r['isomer']=='1': iso.add((r['round'],int(r['sample']),r['lab']))
bad={}; cnt=collections.Counter()
for rd in N:
    assert len(U[rd])==N[rd],(rd,len(U[rd]))
    t=open(f'src/ice/{rd}.txt',encoding='utf-8').read().replace('\f','\n')
    for a in '‐‑–−‒': t=t.replace(a,'-')
    t=t[t.index('summary of responses of all'):]; t=t[:re.search(r'\n\s*10\. +ANNEX 1',t).start()]
    for (r2,s,d) in A:
        if r2!=rd: continue
        i=[x for (q,ss,x) in A if (q,ss)==(rd,s)].index(d)
        for kind,pat,j in(('neg','False negatives',0),('anp','Analysis not performed',1)):
            got=set()
            for m in re.finditer(pat+r'[^\n]*(?:\n[^\n]*)?',t):
                h=re.sub(r'\s+',' ',m[0])
                if not re.search(rf'(?:SM-|Sample[- ]*){s}\b',h): continue
                body=t[m.start():]; e=re.search(r'\n[^\n]*(False negatives|False positives|Analysis not performed|Frequency of use)',body[10:]); body=body[:10+e.start()] if e else body[:1500]
                hd=re.split(r'with respect to',body,maxsplit=1)[-1].split('\n')[0]
                if d.lower() not in hd.lower().replace('∆9','delta-9') and not (len([1 for q in A if q[:2]==(rd,s)])==1): continue
                got|={c for c in re.findall(r'\b[A-Z0-9]{6}\b',body) if c in U[rd]}
            want=OFF[rd,s][i][j]; 
            if len(got)!=want: print('CHECK',rd,s,d,kind,'list',len(got),'table',want)
            for l in got: bad[rd,s,d,l]=kind
def est(rd,S):
    T=[(s,d) for q,s,d in A if q==rd]; n=len(S); ok=lambda l,k:(rd,k[0],k[1],l) not in bad
    p=[(l,k) for l in S for k in T if bad.get((rd,k[0],k[1],l))!='anp']; allok=lambda l:all(ok(l,k) for k in T)
    return [sum(ok(l,k) for l in S for k in T)/n/len(T),sum(ok(*x) for x in p)/len(p),sum(ok(l,k) and k[0] not in fp[rd,l] for l in S for k in T)/n/len(T),sum(map(allok,S))/n,sum(allok(l) and not fp[rd,l] for l in S)/n,sum(all(ok(l,k) or (rd,k[0],l) in iso for k in T) for l in S)/n]
H=['item','item, ANP out','item, FP=0','lab all','lab all, no FP','lab all, isomer ok']; random.seed(1); out=[]
print('round  n  '+' | '.join(H)+' | reported all')
for rd in N:
    S=sorted(U[rd]); e=est(rd,S); B=[est(rd,random.choices(S,k=len(S))) for _ in range(5000)]; ci=[(sorted(b[i] for b in B)[125],sorted(b[i] for b in B)[4874]) for i in range(6)]
    print(rd,N[rd],' '.join(f'{100*x:6.1f}' for x in e),OVERALL[rd]); out+=[(rd,N[rd],h,round(100*x,1),round(100*a,1),round(100*b,1)) for h,x,(a,b) in zip(H,e,ci)]
csv.writer(open('ice_rounds_estimands.csv','w')).writerows([('round','labs','definition','pct','lo','hi')]+out)
V=lambda h:[o[3] for o in out if o[2]==h]
for h in H[1:3]+H[3:5]: print(h,'minus item: mean',round(st.mean(a-b for a,b in zip(V(h),V('item'))),1),'range',round(min(a-b for a,b in zip(V(h),V('item'))),1),round(max(a-b for a,b in zip(V(h),V('item'))),1))
print('isomer ok minus lab all',[round(a-b,1) for a,b in zip(V(H[5]),V(H[3]))]); print('FP penalty on lab all',[round(a-b,1) for a,b in zip(V(H[4]),V(H[3]))])
print('lab-rounds',sum(N.values()),'target results',sum(N[r]*len([1 for q in A if q[0]==r]) for r in N))
print('\nround  observed all-correct | expected if errors were independent across targets')
from math import prod
for rd in N:
    T=[(s,d) for q,s,d in A if q==rd]; S=sorted(U[rd]); p=prod(sum((rd,s,d,l) not in bad for l in S)/len(S) for s,d in T)
    print(rd,len(T),'targets',round(100*est(rd,S)[3],1),round(100*p,1))
