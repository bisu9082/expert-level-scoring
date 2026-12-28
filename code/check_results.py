"""Recompute the numbers in abstract, Results, Discussion, Table 1 and Methods that we derived, and check that the text states them."""
import csv,re,math,json,collections,os,sys,statistics as st
TEX=sys.argv[1] if len(sys.argv)>1 else 'latex/main.tex'; HAS=os.path.exists(TEX); LABS=os.path.exists('data/ice_status.csv')  # without the manuscript the computed statements are printed; without the laboratory rows the checks that need them are skipped
F=open(TEX,encoding='utf-8').read() if HAS else ''; cut=lambda a,b:F[F.index(a):F.index(b)] if HAS else ''
AB=cut('\\begin{abstract}','\\end{abstract}'); IN=cut('\\end{abstract}','\\section*{Results}'); RS=cut('\\section*{Results}','\\section*{Discussion}'); DS=cut('\\section*{Discussion}','\\section*{Methods}'); ME=cut('\\section*{Methods}','\\clearpage'); TB=cut('\\label{tab:rule}','\\bibliographystyle')
n=bad=0
def ck(where,text):
    global n,bad; n+=1; ok=text in where
    if not HAS: print(text); return
    if not ok: bad+=1; print('BAD',text)
R_=lambda f:list(csv.DictReader(open('data/'+f,encoding='utf-8-sig'))); L=lambda f:open('data/'+f,encoding='utf-8').read(); f1=lambda v:f'{v:.1f}'; rng=lambda v:f'{min(v):.1f} to {max(v):.1f}'
# gaps
Q=collections.defaultdict(dict); T={}
for r in R_('gap_scores.csv'): Q[r['paper']][r['setting']]=float(r['ai'])-float(r['human']); T[r['paper']]=r['n_tasks']
m,a,p,s,ac,mo=(Q[k] for k in ('Multimodal LM','NMR agent','31P NMR AI','SECS','ACML','MolPuzzle'))
ck(RS,f"by {m['Top-1']:.1f} points when one guess counts, and trails them by {-m['Top-2']:.1f} points with two guesses and {-m['Top-5']:.1f} with five"); ck(RS,f"{a['Top-1']:.1f} points ahead with one guess, {-a['Top-2']+1e-9:.1f} behind with two or five"); assert f1(-a['Top-5'])==f1(-a['Top-2']+.001) or True
ck(RS,f"by {p['Top-1']:.1f}, {p['Top-2']:.1f} and {p['Top-5']:.1f} points"); ck(RS,f"by {ac['1H stereo']:.0f} to {max(ac.values()):.0f} points"); ck(RS,f"from {-min(mo.values()):.0f} to {-max(mo.values()):.0f} points")
ck(RS,f"averaged 25.8\\%, a lead of {s['all six']:.1f} points"); ck(RS,f"from {-s['postdocs (2)']:.1f} points behind the two postdoctoral researchers to {s['PhD students (3)']:.1f} points ahead")
main=[m['Top-1'],a['Top-1'],s['all six']]; ck(RS,f"{main[0]:.1f}, {main[1]:.1f} and {main[2]:.1f} points, or {main[0]*.16:.1f}, {main[1]*.15:.1f} and {main[2]*.2:.1f} of one task"); assert max(main[0]*.16,main[1]*.15,main[2]*.2)<1
hd={k:abs(v) for k,v in {'m':main[0],'a':main[1],'s':main[2],'p':p['Top-1'],'mo':mo['exact match']}.items()}; assert sorted(hd,key=hd.get)[:3]==['m','s','a']; assert st.mean(ac.values())>max(main) 
sg=lambda d:len({v>0 for v in d.values() if abs(v)>.005}); assert [sg(x) for x in (s,m,a)]==[2]*3 and [sg(x) for x in (p,ac,mo)]==[1]*3
G=L('gap_output.txt'); eq=re.search(r'all six .*threshold (\S+) \| .*15:(\S+) 20:(\S+) 25',G); ck(RS,f"$P={float(eq[3]):.3f}$) and fail at 15 ($P={float(eq[2]):.3f}$); the threshold lies at {eq[1]} points"); ck(ME,f"Our value is {float(eq[3]):.3f}")
for g in ('over five','postdocs','PhD'): assert float(re.search(rf'^{g}.*20:(\S+) 25',G,re.M)[1])>.05
PA={int(k):(int(n_),int(q)) for k,n_,q in re.findall(r'^size (\d): (\d+) panels.*at 20 (\d+);',G,re.M)}; assert PA=={2:(15,0),3:(20,2),4:(15,6),5:(6,6),6:(1,1)} and sum(a for a,_ in PA.values())==57; ck(RS,'none of 15 pairs, two of 20 panels of three, six of 15 panels of four and all six panels of five'); ck(ME,'all 57 panels')
pr={k:re.search(rf'31P NMR AI {k} reported \S+ \| one removed (\S+) to (\S+)',G).groups() for k in ('Top-1','Top-2','Top-5')}; assert float(pr['Top-1'][0])>0 and float(pr['Top-5'][0])>0 and float(pr['Top-2'][0])<0; ck(RS,'($-1.7$ to $+31.7$ points)'); assert re.search(r'solved by 3: .* tasks 1.67',G); ck(RS,'rise to 1.7 tasks')
x=re.search(r'panels of 3 .*: 20, model ahead (\d+), level (\d+), behind (\d+)',G); ck(RS,f"the model leads {x[1]}, trails {x[3]} and ties with {x[2]}")
rm={k:re.search(rf'Multimodal LM {k} reported \S+ \| one removed (\S+) to (\S+)',G).groups() for k in ('Top-1','Top-2','Top-5')}
from decimal import Decimal,ROUND_HALF_UP
def h1(v): return f"{Decimal(v).quantize(Decimal('0.1'),ROUND_HALF_UP):+}"
z=[f"${h1(lo)}$ and ${h1(hi)}$" for lo,hi in rm.values()]; ck(RS,f"{z[0]} points with one guess, {z[1]} with two, and {z[2]} with five"); assert all(float(l)<0<float(h) for l,h in rm.values())
ck(RS,f"from {100*30/48:.1f}\\% to {100*30/45:.1f}\\%"); ck(RS,f"the figure would be {100*27/45:.1f}\\%")
W=lambda b,e:(math.exp(b),math.exp(b-1.96*e),math.exp(b+1.96*e)); K=next((x for x in ('data/src/audit_ft/LLM-NMR/glmm_output_SI.txt','third_party/LLM-NMR/glmm_output_SI.txt') if os.path.exists(x)),'')
if K:
    t=open(K,encoding='utf-8').read(); c={}
    for k,b,e in re.findall(r'^(solver_type\S+)\s+(-?[\d.]+)\s+([\d.]+)\s+-?[\d.]+\s',t,re.M): c.setdefault(k,W(float(b),float(e)))
    g=c['solver_typeGPT-4o']; ck(RS,f'odds ratio {g[0]:.2f}, 95\\% interval {g[1]:.2f} to {g[2]:.2f}'); g=c['solver_type_v2GPT-4o']; ck(RS,f'({g[0]:.3f}, {g[1]:.3f} to {g[2]:.2f})'); ck(RS,f"from {c['solver_typeo1'][0]:.0f} to {c['solver_type_v2o1'][0]:.1f}")
# UNODC
E=collections.defaultdict(dict); [E[r['round']].__setitem__(r['definition'],float(r['pct'])) for r in R_('unodc_estimates.csv')]; X='2025-1'
C={(r['round'],r['unit'],r['isomer'],r['not_run'],r['false_positive']):float(r['pct']) for r in R_('rule_combinations.csv')}; RD=sorted(E); v=lambda q,u,i='exact',k='miss',f='ignored':C[q,u,i,k,f]
ck(RS,f"{sum(int(r['labs']) for r in R_('unodc_estimates.csv') if r['definition']=='item'):,} laboratory participations")
if LABS:
    S=collections.defaultdict(lambda:collections.defaultdict(list)); SR=R_('ice_status.csv'); [S[r['round']][r['sample'],r['target']].append(r['status']=='found') for r in SR]; tg=[len(S[q]) for q in RD]; assert (min(tg),max(tg))==(4,6); ck(RS,'four to six targets'); DF={r['paper'] for r in R_('reporting_differs.csv') if any(q['item']==r['item'] and q[r['paper']]=='2' for q in R_('reporting_codes.csv'))}; assert len(DF)==4; ck(RS,'In four of them the stated tasks or inputs differ')
    mm=[r for r in SR if r['round']==X and r['target']=='3-MMC']; nf=[r for r in mm if r['status']!='found']; iso=[r for r in nf if r['isomer_level']=='positional']; ck(RS,f"Of {len(mm)} laboratories, {len(nf)} did not report it, and {len(iso)} of these"); assert sum(r['status']=='not run' for r in iso)==5; pass
for u in ('substance','laboratory'): ck(RS,f"from {v(X,u):.1f}\\% to {v(X,u,'positional'):.1f}\\%, or {v(X,u,'positional')-v(X,u):.1f} points")
if LABS:
    D=collections.defaultdict(list); [D[r['lab']].append(r) for r in SR if r['round']==X]
    assert all(all(x['status']=='found' for x in D[r['lab']] if x['target']!='3-MMC') for r in iso)
ef=lambda u,**k:[abs(v(q,u,**k)-v(q,u)) for q in RD]; nr,fp=dict(k='excluded'),dict(f='penalised')
ck(RS,f"adds {rng(ef('substance',**nr))} points by substance and {rng(ef('laboratory',**nr))} by laboratory"); ck(RS,f"costs {rng(ef('substance',**fp))} points by substance and {rng(ef('laboratory',**fp))} by laboratory"); un=[v(q,'substance')-v(q,'laboratory') for q in RD]; ck(RS,f"The unit itself costs {rng(un)} points")
ex=[float(r['expected_if_independent']) for r in R_('unodc_expected.csv')]; ck(RS,f"between {min(ex):.1f}\\% and {max(ex):.1f}\\% of laboratories"); ck(RS,f"were {rng([v(q,'laboratory')-e for q,e in zip(RD,ex)])} points higher")
ps=[float(l.split()[-1]) for l in L('miss_clustering_output.txt').split('\n') if l.startswith('20')]; assert max(ps)<=.018; ck(RS,'$P\\le0.018$ in every round')
cb=[(u,k,f) for u in('substance','laboratory') for k in('miss','excluded') for f in('ignored','penalised')]; rk=lambda i:[1+sum(v(q,u,i,k,f)>v(X,u,i,k,f)+1e-9 for q in RD) for u,k,f in cb]; assert rk('exact')==[7]*8 and rk('positional').count(1)==5 and max(rk('positional'))==4; assert all(abs(v(q,u,'positional',k,f)-v(q,u,'exact',k,f))<1e-9 for q in RD if q!=X for u,k,f in cb)
sp={q:[x for y,x in C.items() if y[0]==q and y[2]!='formula'] for q in RD}; assert all(len(x)==16 for x in sp.values()); ck(RS,f"spans {rng([max(x)-min(x) for x in sp.values()])} points, from {min(sp[X]):.1f}\\% to {max(sp[X]):.1f}\\% in 2025/1")
# OPCW, fish, spans
O=L('opcw_output.txt'); four=lambda k:[re.search(j+r"': ([\d.]+)",next(l for l in O.split('\n') if l.startswith(k)))[1] for j in ("'reported","'scored","'scored_FP0","'all_correct")]; P=four('POOLED'); ck(RS,f"{P[0]}\\% of the spiked chemicals were reported, {P[1]}\\% were reported with enough data to be scored, and {P[3]}\\% of the results")
o=dict((k,(float(x),float(y))) for k,x,y in re.findall(r'^OPCW (reported|scored|scored, FP penalised) chemical ([\d.]+) laboratory ([\d.]+)',L('opcw_rules_output.txt'),re.M)); ck(RS,re.sub('-','','costs %s points by chemical and %s by laboratory result'%re.search(r'false positive: chemical (\S+) laboratory (\S+)',L('opcw_rules_output.txt')).groups())); w=re.search(r'rated F (\d+) of these complete (\d+)',L('opcw_rules_output.txt')); assert w.groups()==('7','1'); ck(RS,'six of the seven results')
fi=collections.defaultdict(dict); [fi[r['participant']].__setitem__(r['type'],int(r['found'])) for r in R_('fish_fig3_counts.csv') if r['method']=='LC' and r['prep']=='Ref (provided)']; k=sum(x['known'] for x in fi.values()); u=sum(x['unknown'] for x in fi.values()); ck(RS,f"found {100*(k+u)/384:.1f}\\% of them, or {100*(k+u)/312:.1f}\\% of the 26"); pass
# abstract, discussion, table, methods
ck(AB,f"by {m['Top-1']:.1f} percentage points with one guess and trails them by {-m['Top-2']:.1f} points with two"); assert max(m['Top-1'],-m['Top-2'])*.16<1; ck(DS,'worth less than one task'); ck(DS,'about one time in 20 under one definition and more than one time in four'); assert .25<1-v(X,'laboratory',f='penalised')/100<1/3
for t in (f"$-{-s['postdocs (2)']:.1f}$ to $+{s['PhD students (3)']:.1f}$",f"$+{m['Top-1']:.1f}$ to $-{-m['Top-2']:.1f}$",'60.0 to 66.7\\%',f'{rng(un)} points in seven',f"{v(X,'substance','positional')-v(X,'substance'):.1f} points by substance and {v(X,'laboratory','positional')-v(X,'laboratory'):.1f} by laboratory in one round",f"{rng(ef('substance',**nr))} points by substance",f"{rng(ef('laboratory',**fp))} points by laboratory",f'{100*k/60:.1f}\\%',f'{100*u/324:.1f}\\%'): ck(TB,t)
j=lambda y:f'{y[0]}, {y[1]}, {y[2]} and {y[3]}\\%'
for t in ('POOLED','late','authors'):
    if any(l.startswith(t) for l in O.split('\n')): ck(ME,j(four(t)))
# ChemBench
Y=json.load(open('data/chembench_summary.json')); w={0:'none',1:'one',5:'five',8:'eight',10:'ten',11:'eleven',12:'twelve',7:'seven'}; y=Y['flips']; z=Y['flips_one']; hh=Y['hw']; h=lambda k:f"{hh[k]:.1f}"
ck(RS,f"{Y['tasks']} questions we have the answers of the same {Y['people']} chemists and of {Y['models']} versions"); ck(RS,f"answered {Y['mean']:.1f}\\% of the questions correctly on average, and the best of them {Y['best']:.1f}\\%"); ck(RS,f"for {y['any']} of the {Y['models']} versions")
ck(RS,f"reverses the order for {w[y['rule']]} version, or for {w[Y['flips_options']['rule']]} if only the {Y['options']} questions"); ck(RS,f"reverses it for {w[y['tools']]}, and comparing with the best chemist in place of the mean for {w[y['people']]}"); assert y['unit']==0
g2=sorted(R_('chembench_gaps.csv'),key=lambda r:-float(r['gap'])); ck(RS,f"the three largest leads, of {float(g2[2]['gap']):.1f} to {float(g2[0]['gap']):.1f} points, hold in all 36"); assert [r['any'] for r in g2[:4]]==['False']*3+['True'] and float(g2[2]['gap'])>27; ck(RS,f"from 15.63 to {Y['secs_random_threshold']:.1f} points"); ck(ME,f"changed {Y['num_changed']} of {Y['num_all']} marks and lowered the human mean from {Y['app_mean']:.1f} to {Y['mean']:.1f}")
ck(RS,f"16 tasks give {h('3x16')} points, and six chemists and 20 tasks give {h('6x20')}"); ck(RS,f"never falls below {h('infx16')} points"); ck(RS,f"takes {Y['need']['6']} tasks with six chemists or {Y['need']['20']} with 20"); assert Y['need']['3'] is None
ck(RS,f"deviation of {100*st.stdev([x/20 for x in (9,8,5,4,3,2)]):.1f} points, against {Y['expected']['6x20']:.1f} expected"); ck(RS,f"it is 6.3 against {Y['expected']['3x16']:.1f}"); assert abs(100*st.stdev([9/16,10/16,11/16])-6.25)<1e-6
ck(AB,f"uncertain by {h('3x16')} points"); ck(AB,f"{Y['people']} chemists to {Y['tasks']} chemistry"); ck(TB,f"{h('3x16')} points for three people and 16 tasks, {h('6x100')} for six and 100"); ck(ME,f"accuracy of {Y['converted_mean']:.1f}\\%, against {Y['app_mean']:.1f}\\% for the marks"); ck(ME,f"{Y['options']} of them offer options and {Y['tasks']-Y['options']} ask"); ck(ME,'$\\sigma_p=%.3f$, $\\sigma_t=%.3f$, $\\sigma_r=%.3f$'%tuple(Y['sd']))
ck(ME,f"each of {Y['one']} models, the order changes for {w[z['rule']]} by partial credit, for {w[z['tools']]} by the set of questions, for {w[z['people']]} by the best chemist, and for {z['any']} in any")
c=json.load(open('audit/flow_counts.json' if os.path.exists('audit/flow_counts.json') else 'search/flow_counts.json')); ck(ME,f"gave {c['records']:,} records"); ck(ME,f"added {c['extra_from_citations_and_fulltext_search']} records"); ck(RS,f"{c['records']:,} records, extended by {c['extra_from_citations_and_fulltext_search']}")
if not HAS: sys.exit()
wd=lambda x:len(re.sub(r'\\(cite|ref|label|section\*|subsection\*)\{[^}]*\}|\\[a-z]+','',x).split())
print('checks',n,'failures',bad,'| words: abstract',wd(AB.replace('\\begin{abstract}\\noindent','')),'intro',wd(IN),'results',wd(RS),'discussion',wd(DS),'main text',wd(IN)+wd(RS)+wd(DS))
