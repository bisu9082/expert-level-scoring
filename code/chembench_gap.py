"""Rescore ChemBench answers by person and task. Usage: python3 chembench_gap.py <chembench clone>"""
import sys,json,glob,os,re,ast,itertools
import numpy as np,pandas as pd
R=os.path.join(sys.argv[1],'reports'); OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','data')
norm=lambda s:re.sub(r'\W+','',s.lower())[:300]
d=pd.read_csv(R+'/humans/responses_updated_cleaned_toolUseAllowed.csv')
d['k']=d.answer.map(lambda a:norm(ast.literal_eval(a)['input']))
name={}
for p in glob.glob(R+'/humans/reports/tool-*/*/*.json'):
    j=json.load(open(p))[0]; q=j['prompt'].split('Question: ',1)[-1].split('\n\nOptions')[0].split('\n\nConstraints')[0]
    name.setdefault(norm(q),j['name'])
d['name']=d.k.map(name)
def number(x):
    x=re.sub(r'\s*(?:x|X|\*|·|×)\s*10\s*\^?\s*','e',str(x).strip().replace('−','-')); x=re.sub(r'(?<=\d),(?=\d)','.',x)
    t=re.fullmatch(r'(\d+(?:\.\d+)?)([+-])',x)
    if t: return float(t[2]+t[1])
    t=re.search(r'[+-]?\d*\.?\d+(?:[eE][+-]?\d+)?',x); return float(t[0]) if t else None
near=lambda err,key: err<=.01*abs(key)+1e-30  # numerical answers, people and models alike: within 1% of the key
NUM={}
def score(r):
    c=[x.strip() for x in str(r.correctAnswer).split(',')]
    if len(c)>1 and set(c)<={'0','1'}:
        key={i for i,x in enumerate(c) if x=='1'}; g={int(x) for x in str(r.givenAnswer).split(',')}
        h=len(g&key); return True,float(g==key),2*h/(len(g)+len(key)),max(0,(h-len(g-key))/len(key))
    key=number(r.correctAnswer); g=number(r.givenAnswer)
    if key is None: return (False,)+(float(r.score),)*3
    NUM[r['name']]=key; return (False,)+(float(g is not None and near(abs(g-key),key)),)*3
d[['mc','strict','f1','penal']]=d.apply(score,axis=1,result_type='expand')
n=d.groupby('userId').questionId.nunique(); keep=sorted(n[n==n.max()].index)
e=d[d.userId.isin(keep)&d.name.notna()].drop_duplicates(['userId','name']); rules=['strict','f1','penal']
P={r:e.pivot(index='userId',columns='name',values=r) for r in rules}
M={}
for f in glob.glob(R+'/*/*.json'):
    m=f.split('/')[-2]
    if os.path.basename(f)==m+'.json' and m!='random_baseline':
        j=json.load(open(f)); M[m]={x['question_name']:x for x in j['model_scores']}
Q=[q for q in P['strict'].columns if P['strict'][q].notna().all() and all(q in v for v in M.values())]
S={r:P[r][Q].to_numpy(float) for r in rules}; meta=e.drop_duplicates('name').set_index('name').loc[Q]
def ms(x,r):
    a=float(x['all_correct'] or 0); f=x['f1']
    if (f is None or f!=f) and x['question_name'] in NUM and x['mae'] is not None: return float(x['mae']==x['mae'] and near(x['mae'],NUM[x['question_name']]))
    if r=='strict' or f is None or f!=f: return a
    if r=='f1': return float(f)
    c,m,w=x['correct_classes'] or 0,x['missed_classes'] or 0,x['extra_classes'] or 0
    return max(0,(c-w)/max(c+m,1))
A={m:{r:np.array([ms(M[m][q],r) for q in Q]) for r in rules} for m in M}
tool=meta.toolUseAllowed.to_numpy(bool); top=meta.topic.to_numpy(); mc=meta.mc.to_numpy(bool)
def grid(m,sub=None):
    g={}
    base=np.ones(len(Q),bool) if sub is None else sub
    for r,u,t,p in itertools.product(rules,('question','topic'),('all','allowed','not allowed'),('mean','best')):
        k=base&{'all':np.ones(len(Q),bool),'allowed':tool,'not allowed':~tool}[t]
        if u=='question': w=k/k.sum()
        else:
            T=[z for z in np.unique(top[k])]; w=sum((k&(top==z))/(k&(top==z)).sum() for z in T)/len(T)
        h=S[r]@w; g[r,u,t,p]=100*(A[m][r]@w-(h.mean() if p=='mean' else h.max()))
    return g
b=('strict','question','all','mean'); flip=lambda v:min(v)<-1e-9 and max(v)>1e-9
def table(sub=None):
    o=[]
    for m in A:
        g=grid(m,sub); one=lambda i:[v for k,v in g.items() if all(k[j]==b[j] for j in range(4) if j!=i)]
        o.append(dict(model=m,gap=g[b],best=g[b[:3]+('best',)],lo=min(g.values()),hi=max(g.values()),rule=flip(one(0)),unit=flip(one(1)),tools=flip(one(2)),people=flip(one(3)),any=flip(list(g.values())),mean_only=flip([v for k,v in g.items() if k[3]=='mean'])))
    return pd.DataFrame(o).sort_values('gap',ascending=False)
fam=[m for m in A if not re.search('T-one|react|paper-qa',m)]
t=table(); t['one_version']=t.model.isin(fam); t.to_csv(OUT+'/chembench_gaps.csv',index=False,float_format='%.3f')
X=S['strict']; h=X.mean(1); neg=[q for q in Q if NUM.get(q,1)<=0]; print('numerical keys <=0:',len(neg),'people there: app',e[e.name.isin(neg)].score.mean().round(3),'ours',e[e.name.isin(neg)].strict.mean().round(3),'| models there: repository',np.mean([M[m][q]['all_correct'] or 0 for m in M for q in neg]).round(3),'ours',np.mean([ms(M[m][q],'strict') for m in M for q in neg]).round(3)); en=e[e.name.isin(Q)&~e.mc.astype(bool)]; print('numerical: app',en.score.mean().round(3),'ours',en.strict.mean().round(3),'changed',int((en.score!=en.strict).sum()),'of',len(en),'| unparsed',sum(q not in NUM for q in en.name.unique()))
print('people',len(X),'tasks',len(Q),'mc',mc.sum(),'tools allowed',tool.sum(),'human mean %.3f best %.3f min %.3f'%(h.mean(),h.max(),h.min()),'models',len(A))
print(t.round(1).to_string(index=False)); cols=['rule','unit','tools','people','mean_only','any']
print('order changes:',t[cols].sum().to_dict()); print('ahead of mean',(t.gap>0).sum(),'ahead of best',(t.best>1e-9).sum())
tm=table(mc); print('MC only',tm[cols].sum().to_dict())
tf=t[t.model.isin(fam)]; print('one version',len(tf),tf[cols].sum().to_dict())
# variance components
def comp(a,X):
    D=a-X; K,N=D.shape; g=D.mean(); r=D.mean(1); c=D.mean(0)
    msp=N*((r-g)**2).sum()/(K-1); msq=K*((c-g)**2).sum()/(N-1); mse=((D-r[:,None]-c+g)**2).sum()/((K-1)*(N-1))
    return max(0,(msp-mse)/N),max(0,(msq-mse)/K),mse
V={m:comp(A[m]['strict'],X) for m in A}; hw=lambda v,k,n:196*np.sqrt(v[0]/k+v[1]/n+v[2]/(k*n))
v=pd.DataFrame(V,index=['person','task','residual']).T; v.to_csv(OUT+'/chembench_variance.csv',float_format='%.6f'); print('components (SD) median',np.sqrt(v.median()).round(3).to_dict())
med=v.median().tolist(); H=lambda k,n:196*np.sqrt(med[0]/k+med[1]/n+med[2]/(k*n))
need=lambda k,w:int(np.ceil((med[1]+med[2]/k)/((w/196)**2-med[0]/k))) if (w/196)**2>med[0]/k else None
con={u:[] for u in keep}
for f in glob.glob(R+'/humans/*_h_*tool.json'):
    u=os.path.basename(f).split('_h_')[0]
    if u in con: con[u]+=[x['all_correct'] or 0 for x in json.load(open(f))['model_scores'] if x['question_name'] in Q]
json.dump(dict(app_mean=100*float(e[e.name.isin(Q)].score.mean()),num_changed=int((en.score!=en.strict).sum()),num_all=len(en),keys_neg=len(neg),secs_random_threshold=100/24+H(6,20)/1.959964*1.644854,people=len(X),tasks=len(Q),options=int(mc.sum()),models=len(A),mean=100*h.mean(),best=100*h.max(),converted_mean=100*float(np.mean([np.mean(c) for c in con.values()])),flips={c:int(t[c].sum()) for c in cols},flips_one={c:int(tf[c].sum()) for c in cols},one=len(tf),flips_options={c:int(tm[c].sum()) for c in cols},sd=[float(x)**.5 for x in med],hw={'3x16':H(3,16),'6x20':H(6,20),'infx16':H(1e12,16),'6x100':H(6,100)},need={'6':need(6,10),'20':need(20,10),'3':need(3,10)},expected={'6x20':100*(med[0]+med[2]/20)**.5,'3x16':100*(med[0]+med[2]/16)**.5}),open(OUT+'/chembench_summary.json','w'),indent=1)
rng=np.random.default_rng(20261228)
for k,n in((2,7),(3,16),(6,20),(10,50),(6,100),(19,100),(20,250)):
    z=np.array([hw(V[m],k,n) for m in A]); s=''
    if k<=6 and n<=20:
        m='gpt-4o'; E=[A[m]['strict'][q].mean()-X[np.ix_(p,q)].mean() for p,q in((rng.integers(0,len(X),k),rng.integers(0,len(Q),n)) for _ in range(20000))]; s=' resampling gpt-4o 1.96SD %.1f vs formula %.1f'%(196*np.std(E),hw(V[m],k,n))
    print(k,n,'95%% half-width median %.1f range %.1f-%.1f'%(np.median(z),z.min(),z.max()),s)
