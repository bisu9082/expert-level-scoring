"""UNODC ICE Seized Materials, any round 2022/1-2025/1: lab x substance marks, false-positive list, official counts."""
import re,sys,csv,collections,glob,os
src,out=sys.argv[1],sys.argv[2]
CODE=re.compile(r'^\s{0,8}([0-9A-Z]{6})\s+(\S.*)$'); MARK=re.compile(r'^(\+|-|ANP)(\s+(\+|-|ANP))*$')
res=[];fps=[];off=[]
for f in sorted(glob.glob(src+'/20??-?.txt')):
    rd=os.path.basename(f)[:-4]; L=open(f,encoding='utf-8').read().replace('\f','\n')
    for a in '‐‑–−‒': L=L.replace(a,'-')
    L=L.split('\n')
    st=[(i,int(m[1])) for i,l in enumerate(L) if (m:=re.search(r'^\s+Statement of findings for (?:Test\s+Sample|SM)\s*-?\s*(?:SM\s*-\s*)?(\d)',l))]
    for s,k in st:
        e=next((j for j in range(s+1,len(L)) if re.match(r'^\d+\. +ANNEX',L[j].strip())),len(L))
        h=next(j for j in range(s+1,s+9) if L[j].strip().startswith('Code'))
        names=[re.sub(r'\s+',' ',x.strip()) for x in re.split(r'\s{2,}',L[h].strip())[1:]]
        for l in L[s:e]:
            m=CODE.match(l)
            if m and MARK.match(m[2].strip()):
                v=m[2].split()
                if len(v)!=len(names): print('WIDTH',rd,k,names,l.strip()[:80]); continue
                res+=[(rd,k,m[1],n,{'+':'pos','-':'neg','ANP':'anp'}[x]) for n,x in zip(names,v)]
    sm=mode=None; stop=[i for i,l in enumerate(L) if re.match(r'^\s*\d+\. +ANNEX 1',l) and '....' not in l][0]
    for l in L[:stop]:
        if m:=re.search(r'summary of responses.*Sample[- ]*(?:SM-)?(\d)|identification of (?:SM-|Test Sample-?)(\d)',l,re.I): sm=int(m[1] or m[2])
        if m:=re.search(r'(False positives|False negatives|Correct identification|Analysis not performed|Frequency of use)\*?\s*(?:of|for|with)?[^.]*?(?:(?:SM|Sample)[- ]*(?:SM-)?(\d))?',l):
            if re.search(r'Number of',l): continue
            mode=m[1]
            if d:=re.search(r'(?:SM-|Sample[- ]+)(\d)',l): sm=int(d[1])
            continue
        if re.match(r'^\s*\d+\.\s+[A-Z]',l) and '...' not in l: mode=None
        if mode=='False positives' and sm:
            m=re.match(r'^\s+([0-9A-Z]{6})\s+(\S.*?)\s{2,}([\d][\d, ]*)$',l)
            if m: fps.append([rd,sm,m[1],m[2].strip(),m[3].strip()])
            elif fps and fps[-1][0]==rd and re.match(r'^\s{25,}\S',l) and not re.search(r'Copyright|Page|International|Summary|Substance|Collab',l): fps[-1][3]+=' '+l.strip()
        if mode=='Correct identification' and (m:=re.match(r'^\s+(\S.*?)\s{2,}(\d+)\s+([\d.]+)\s*%',l)): off.append((rd,sm,m[1],int(m[2]),float(m[3])))
w=lambda n,h,r:csv.writer(open(f'{out}_{n}.csv','w',encoding='utf-8')).writerows([h]+r)
w('marks',('round','sample','lab','target','result'),res);w('fp',('round','sample','lab','reported','tech'),fps);w('official',('round','sample','target','n','pct'),off)
c=collections.Counter((a,b,t,r) for a,b,_,t,r in res)
for a,b,t in dict.fromkeys((a,b,t) for a,b,_,t,_ in res): print(a,b,t[:45],[c[a,b,t,x] for x in('pos','neg','anp')],'| official',[(o[2][:28],o[3]) for o in off if o[:2]==(a,b)])
print('dups',[k for k,v in collections.Counter(x[:4] for x in res).items() if v>1][:5])
print('FP labs',sorted(collections.Counter((x[0],x[1]) for x in fps).items()))
