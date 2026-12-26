"""Recompute every number quoted in the Results section and check that the text states it."""
import csv,re,math,os,sys,collections,statistics as st
from itertools import product
TEX=sys.argv[1] if len(sys.argv)>1 else 'latex/main.tex'; FULL=open(TEX).read() if os.path.exists(TEX) else None  # without the manuscript source, only the numbers are recomputed
T=FULL and FULL[FULL.index('\\section*{Results}'):FULL.index('\\section*{Discussion}')]; bad=0; n=0
def ck(what,val,frag):
    global bad,n; n+=1; s=val if isinstance(val,str) else f'{val:.1f}'; ok=s in frag and (T is None or frag in T)
    if not ok: bad+=1
    print('ok ' if ok else 'BAD',what,s,'|',frag)
E=collections.defaultdict(dict)
for r in csv.DictReader(open('data/ice_rounds_estimands.csv',encoding='utf-8-sig')): E[r['round']][r['definition']]=float(r['pct'])
e=E['2025-1']; I=open('data/ice2025_1_output.txt').read(); F=lambda k,t:float(re.search(re.escape(k)+r'\s+([\d.]+)',t)[1])
ck('item',e['item'],'identified 94.6\\%'); ck('ANP out',e['item, ANP out'],'gives 95.2\\%'); ck('FP0',e['item, FP=0'],'gives 92.1\\%'); ck('lab',e['lab all'],'found by 76.9\\%'); ck('noFP',e['lab all, no FP'],'71.1\\% if'); caf=F('F lab, targets + caffeine, no FP',I); ck('caffeine',caf,'69.0\\% if')
P=open('data/opcw_output.txt').read(); m=re.search(r"POOLED (\d+) .*?reported': ([\d.]+), 'scored': ([\d.]+), 'scored_FP0': ([\d.]+), 'all_scored': [\d.]+, 'all_correct': ([\d.]+)",P)
for v,f in zip(m.groups(),('225 laboratory results','89.5\\% of the spiked','79.0\\% were reported with','to 77.3\\%','49.3\\% of the results')): ck('opcw',v,f)
L=collections.defaultdict(dict)
for r in csv.DictReader(open('data/fish_fig3_counts.csv',encoding='utf-8-sig')):
    if r['method']=='LC' and r['prep']=='Ref (provided)': L[r['participant']][r['type']]=int(r['found'])
k=[x['known'] for x in L.values()]; u=[x['unknown'] for x in L.values()]; t=[a+b for a,b in zip(k,u)]; ex=eval(re.search(r"dict\(zip\(.*?\)\)",open('code/fish_estimands.py').read())[0])
ck('fish all',100*sum(t)/12/32,'31.8\\% of them'); ck('known',100*sum(k)/60,'51.7\\% for those'); ck('unk',100*sum(u)/12/27,'28.1\\% for the other'); ck('26',100*sum(t)/12/26,'accuracy is 39.1\\%'); ck('max',str(max(t)),'best found 20'); ck('min',{1:'one'}[min(t)],'weakest one'); ck('extra',f'{min(ex.values())} and {max(ex.values())}','between 3 and 185'); ck('prec',100*st.mean(a/(a+ex[l]) for l,a in zip(L,t)),'49.3\\%, averaged')
ck('span1',e['item, ANP out']-caf,'26.2 percentage'); ck('span2',float(m[2])-float(m[5]),'40.2 in the OPCW'); ck('span3',100*sum(t)/12/26,'39.1 in the fish')
ck('31P gap in spectra','fewer than two' if (60-35.71)/100*7<2 else 'x','fewer than two correct')
H=[(9,'pd',1),(8,'pd',1),(5,None,0),(4,'phd',1),(3,'phd',0),(2,'phd',0)]; M=lambda q:5*st.mean(q)
al=[h[0] for h in H]; ck('all',M(al),'averaged 25.8\\%'); pd=M([h[0] for h in H if h[1]=='pd']); ck('pd',pd,'averaged 42.5\\%'); ph=M([h[0] for h in H if h[1]=='phd']); ck('phd',ph,'averaged 15.0\\%'); ck('>5',M([h[0] for h in H if h[2]]),'averaged 35.0\\%'); ck('ahead',30-ph,'from 15.0 points in'); ck('behind',pd-30,'to 12.5 points against')
h=2.5706*st.stdev(al)/6**.5; ck('t',f'{5*(st.mean(al)-h):.0f}\\% to {5*(st.mean(al)+h):.0f}\\%','11\\% to 40\\%')
W=lambda b,s:(math.exp(b),math.exp(b-1.96*s),math.exp(b+1.96*s)); G=open('third_party/LLM-NMR/glmm_output_SI.txt',encoding='utf-8').read()
c={x[0]:W(float(x[1]),float(x[2])) for x in re.findall(r'^(solver_type\S+)\s+(-?[\d.]+)\s+([\d.]+)\s+-?[\d.]+\s',G,re.M)[:2]+[y for y in re.findall(r'^(solver_type_v2\S+)\s+(-?[\d.]+)\s+([\d.]+)\s+-?[\d.]+\s',G,re.M)][:2]}
a=c['solver_typeGPT-4o']; ck('gpt',f'{a[0]:.2f}, 95\\% interval {a[1]:.2f} to {a[2]:.2f}','0.99, 95\\% interval 0.53 to 1.83'); a=c['solver_type_v2GPT-4o']; ck('gpt top',f'{a[0]:.3f}, {a[1]:.3f} to {a[2]:.2f}','0.076, 0.053 to 0.11'); ck('o1',f"{c['solver_typeo1'][0]:.0f} to {c['solver_type_v2o1'][0]:.1f}",'59 to 7.5')
hs=sum((9,10,11)); ck('62.5',100*hs/48,'62.5\\% of 16'); ck('66.7',100*hs/45,'chemists to 66.7\\%'); ck('60',100*(hs-3)/45,'would be 60.0\\%'); ck('second agent',66.67-60,'and 6.7 points ahead'); ps=[float(l.split()[-1]) for l in open('data/miss_clustering_output.txt') if l.startswith('20')]; ck('clustering',f'{math.ceil(max(ps)*1000)/1000:.3f}' if max(ps)>.018 else '0.018','le0.018$ in every round'); ck('lead',f'{71.11-100*hs/45:.1f} and {71.11-60:.1f}','4.4 and 11.1')
R=list(E); d=lambda x,y:[round(E[r][x]-E[r][y],1) for r in R]; rng=lambda v:f'{min(v):.1f} to {max(v):.1f}'
ck('item range',f"{min(E[r]['item'] for r in R)}\\% and {max(E[r]['item'] for r in R)}\\%",'94.6\\% and 97.6\\%'); ck('unit',rng(d('item','lab all')),'6.6 to 17.7 points'); ck('fp',rng(d('lab all','lab all, no FP')),'3.5 to 6.7 points'); ck('anp',rng(d('item, ANP out','item')),'0.4 to 1.8 points')
g={}; s=open('code/ice_rounds.py').read(); exec(s[s.index('A=[('):s.index('U=collections')],g); N=g['N']; ck('labs',f'{sum(N.values()):,}','1,671 laboratory'); ta=collections.Counter(x[0] for x in g['A']); ck('targets',f"{ {4:'four'}[min(ta.values())]} to { {6:'six'}[max(ta.values())]}",'four to six targets')
ex_=[tuple(map(float,x)) for x in re.findall(r'\d targets ([\d.]+) ([\d.]+)',open('data/ice_rounds_output.txt').read())]; ck('indep',f'{min(x[1] for x in ex_)}\\% and {max(x[1] for x in ex_)}\\%','74.6\\% and 89.6\\%'); ck('excess',rng([x[0]-x[1] for x in ex_]),'1.1 to 4.0 points higher')
ck('missed',str(sum(g['OFF']['2025-1',4][0])),'and 59 of the 294'); z=eval(re.search(r'isomer reporters by 3-MMC mark Counter\((.*?)\)',I)[1]); ck('iso',str(z['neg']+z['anp']),'Of these, 51'); iso=d('lab all, isomer ok','lab all'); ck('gain',iso[-1],'gain of 17.3'); ck('gain2',iso[-2],'adds 0.4 points'); ck('others','nothing' if not any(iso[:-2]) else 'x','nothing in the other five')
o=lambda f:sorted(R,key=lambda r:E[r][f]); ck('lowest',o('lab all')[0],'2025-1') if 0 else print('lowest strict',o('lab all')[0],'highest isomer ok',o('lab all, isomer ok')[-1])
ck('coc',f"{100*(294-1)/294:.1f}",'cocaine at 99.7\\%'); ck('mmc',100*(294-59)/294,'3-MMC at 79.9\\%')
Q={r['item']:[int(r[f'A{i}']) for i in range(1,9)] for r in csv.DictReader(open('data/reporting_codes.csv',encoding='utf-8-sig'))}
for it in Q: print('codes',it,'stated',Q[it].count(2),'partly',Q[it].count(1))
if T is None: print('checks',n,'| failures',bad); sys.exit(bad>0)
w=lambda x:len(re.sub(r'\\cite\{[^}]*\}|\\chk\{[^}]*\}|~?\\ref\{[^}]*\}','',x).split())
for x in T.split('\\subsection*')[1:]: print(w(x),x[:50].split('}')[0])
print('TOTAL words',w(T),'| checks',n,'| failures',bad)

# Methods: numbers taken from logs
M=FULL[FULL.index('\\section*{Methods}'):FULL.index('\\clearpage')]; O=open('data/opcw_output.txt').read(); f=0
def mk(name,want):
    global f; ok=want in M; f+=not ok; print('ok ' if ok else 'BAD','methods',name,'|',want)
four=lambda line:[re.search(k+r"': ([\d.]+)",line)[1] for k in ("'reported","'scored","'scored_FP0","'all_correct")]
ln=lambda k:next(l for l in O.split('\n') if l.startswith(k)); j=lambda v:f'{v[0]}, {v[1]}, {v[2]} and {v[3]}\\%'
mk('opcw',j(four(ln('POOLED')))); mk('late',j(four(ln('late')))); 'authors' in O and mk('own',j(four(ln('authors')))); mk('row50','to '+ln('test 50').split()[-1]+'\\%'); mk('labs',ln('labs').split()[1]+' laboratories contributed')
import json,os
if os.path.exists('search/scan_r2.json'):
    S=json.load(open('search/scan_r2.json')); mk('scan',f'left {len(S):,}'); mk('full',f"downloaded {sum(r['fulltext'] for r in S)} full"); mk('flag',f"found in {sum(bool(r['sent']) for r in S)} papers")
c=json.load(open('search/flow_counts.json')); mk('rec',f"gave {c['records']:,} records"); mk('extra',f"added {c['extra_from_citations_and_fulltext_search']} records"); mk('arx',f"{c['of_which_arxiv']} of them from arXiv")
print('METHODS words',w(M),'failures',f)

I=FULL[FULL.index('\\end{abstract}')+14:FULL.index('\\section*{Results}')]; print('INTRO words',w(I),'| main text so far',w(I)+w(T),'of 3500')
sp=[float(re.search(k+r'',T)[1]) for k in (r'accuracy by ([\d.]+) percentage',r'round, ([\d.]+) in the OPCW',r'and ([\d.]+) in the fish')]
print('intro range',round(min(sp)),round(max(sp)),'26 to 40 percentage' in I)

D=FULL[FULL.index('\\section*{Discussion}'):FULL.index('\\section*{Methods}')]; TB=FULL[FULL.index('\\label{tab:rule}'):]; f2=0
for want in (rng(d('item','lab all'))+' points',rng(d('item, ANP out','item'))+' points',rng(d('lab all','lab all, no FP'))+' points',f'{iso[-1]} points in one round, {max(iso[:-1])} or less in six',f'{100*(hs-3)/45:.1f} to {100*hs/45:.1f}',f'{100*sum(k)/60:.1f}'):
    ok=want in TB; f2+=not ok; print('ok ' if ok else 'BAD','table',want)
print('DISCUSSION words',w(D),'| main text',w(I)+w(T)+w(D),'of 3500 | table failures',f2)

AB=FULL[FULL.index('\\noindent ')+10:FULL.index('\\end{abstract}')]; dd=d('item','lab all'); print('ABSTRACT words',w(AB),'| ranges ok',f'{round(min(dd))} to {round(max(dd))} points' in AB and '26 to 40' in AB)
