"""Extract lab x target results from a UNODC ICE Seized Materials summary report
(pdftotext -layout output) and reconcile them with the report's own counts."""
import re,sys,csv,collections
L=open(sys.argv[1],encoding='utf-8').read().replace('\f','\n').split('\n'); out=sys.argv[2]
CODE=re.compile(r'^\s{0,6}([0-9A-Z]{6})\s+(\S.*)$')
start=[i for i,l in enumerate(L) if re.search(r'^\s+Statement of findings for (?:Test Sample[- ]?|SM-)',l)]
ends=[next((j for j in range(s+1,len(L)) if re.match(r'^\d+\. +ANNEX',L[j].strip())),len(L)) for s in start]
MARK=re.compile(r'^(\+|-|–|ANP)(\s+(\+|-|–|ANP))*$')
res=[]; heads={}
for k,(s,e) in enumerate(zip(start,ends),1):
    h=next(L[j] for j in range(s+1,s+8) if L[j].strip().startswith('Code'))
    names=[x.strip() for x in re.split(r'\s{2,}',h.strip())[1:]]; heads[k]=names
    for l in L[s:e]:
        m=CODE.match(l)
        if m and MARK.match(m.group(2).strip()):
            v=m.group(2).split()
            if len(v)!=len(names): print('WIDTH',k,l.strip()); continue
            for n,x in zip(names,v): res.append((f'SM-{k}',m.group(1),n,{'+':'pos','-':'neg','–':'neg','ANP':'anp'}[x]))
# false positives
fp=[]; sm=None; on=False
stop=min(i for i,l in enumerate(L) if i>400 and re.match(r'^10\. +ANNEX 1',l.strip()))
for l in L[400:stop]:
    m=re.search(r'False positives\*? for .*?(SM-\d|Sample-\d)',l)
    if m: sm=m.group(1); on=True; continue
    if re.search(r'False negatives\*',l): on=False
    if on:
        m=re.match(r'^\s+([0-9A-Z]{6})\s+(\S.*?)\s{2,}([\d, ]+)$',l)
        if m: fp.append([sm,m.group(1),m.group(2).strip(),m.group(3).strip()])
        elif fp and re.match(r'^\s{35,}[A-Za-z]',l) and 'Substance' not in l and 'International' not in l and 'Summary' not in l and 'Copyright' not in l and fp[-1][2].endswith(','): fp[-1][2]+=' '+l.strip()
csv.writer(open(out+'_results.csv','w')).writerows([('sample','lab','target','result')]+res)
csv.writer(open(out+'_fp.csv','w')).writerows([('sample','lab','reported','tech')]+fp)
c=collections.Counter((a,n,r) for a,_,n,r in res)
for k,ns in heads.items():
    for n in ns: print(f'SM-{k}',n,{r:c[(f'SM-{k}',n,r)] for r in('pos','neg','anp')},'labs',len({x[1] for x in res if x[0]==f'SM-{k}' and x[2]==n}))
print('FP labs',collections.Counter(x[0] for x in fp))
