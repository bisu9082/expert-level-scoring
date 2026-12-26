"""One ICE round, several definitions of 'expert accuracy'. Lab = cluster."""
import csv,re,sys,random,collections
b=sys.argv[1]; txt=open(sys.argv[2],encoding='utf-8').read().replace('\f','\n')
R=list(csv.DictReader(open(b+'_results.csv'))); F=list(csv.DictReader(open(b+'_fp.csv')))
r={(x['sample'],x['lab'],x['target']):x['result'] for x in R}; labs=sorted({x['lab'] for x in R})
M='3,4-Methylenedioxymetamfetamine (MDMA)'
T=[('SM-1','Cocaine'),('SM-2',M),('SM-3','Heroin'),('SM-3','Fentanyl'),('SM-4','3-methylmethcathinone')]
C=T+[('SM-2','Caffeine'),('SM-3','Caffeine'),('SM-4','Caffeine')]
fp=collections.defaultdict(set); [fp[x['lab']].add(x['sample']) for x in F]
# reconcile with the official FN lists
def fn(sm,t):
    s=txt.index(f'False negatives* for {sm} with respect to {t}'); e=min(i for i in(txt.find('Analysis not performed',s),txt.find('False negatives*',s+30)) if i>0)
    return set(re.findall(r'\b(?=[A-Z0-9]*\d|[A-Z]{6}\b)[A-Z0-9]{6}\b',txt[s:e]))
for sm,t,k in(('SM-3','Fentanyl','Fentanyl'),('SM-4','3-MMC','3-methylmethcathinone')):
    a={l for l in labs if r[(sm,l,k)]=='neg'}; o=fn(sm,t); print('RECONCILE',sm,t,'annex',len(a),'official',len(o),'annex-only',sorted(a-o),'official-only',sorted(o-a))
iso=[x for x in F if x['sample']=='SM-4' and re.search(r'[24]-MMC',x['reported'])]
isoL={x['lab'] for x in iso}; print('SM-4 FP that are positional isomers',len(isoL),'of',sum(x['sample']=='SM-4' for x in F))
print('isomer reporters by 3-MMC mark',collections.Counter(r[('SM-4',l,'3-methylmethcathinone')] for l in isoL))
ok=lambda l,k:r[(k[0],l,k[1])]=='pos'
def est(S):
    n=len(S); d={}
    d['A item, target reported (ANP = wrong)']=sum(ok(l,k) for l in S for k in T)/(n*5)
    p=[(l,k) for l in S for k in T if r[(k[0],l,k[1])]!='anp']; d['B item, ANP excluded']=sum(ok(*x) for x in p)/len(p)
    d['C item, zero if any FP in sample']=sum(ok(l,k) and k[0] not in fp[l] for l in S for k in T)/(n*5)
    d['D lab, all five targets']=sum(all(ok(l,k) for k in T) for l in S)/n
    d['E lab, all targets and no FP']=sum(all(ok(l,k) for k in T) and not fp[l] for l in S)/n
    d['F lab, targets + caffeine, no FP']=sum(all(ok(l,k) for k in C) and not fp[l] for l in S)/n
    d['G lab, D but any MMC isomer accepted']=sum(all(ok(l,k) for k in T[:4]) and (ok(l,T[4]) or l in isoL) for l in S)/n
    return d
e=est(labs); random.seed(1); B=[est(random.choices(labs,k=len(labs))) for _ in range(5000)]
print('labs',len(labs))
for k in e:
    v=sorted(x[k] for x in B); print(f'{k:42s}{100*e[k]:6.1f}  [{100*v[125]:.1f}, {100*v[4874]:.1f}]')
print('per target',{k[0]+' '+k[1][:8]:round(100*sum(ok(l,k) for l in labs)/len(labs),1) for k in T})
# strict on 3-MMC: positive mark, no FP
print('3-MMC pos but FP-listed isomer',sorted(l for l in isoL if ok(l,T[4])))
