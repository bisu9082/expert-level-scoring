"""Panels used by figures_main.py. Every number is read from data/ or recomputed; run from the project root."""
import csv,re,collections,math,sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch,Rectangle
matplotlib.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Liberation Sans','DejaVu Sans'],'font.size':8,'axes.titlesize':8.5,'axes.labelsize':8,'xtick.labelsize':7,'ytick.labelsize':7,'legend.fontsize':7,'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.8,'axes.axisbelow':True,'axes.grid':True,'grid.linewidth':.5,'grid.alpha':.4,'legend.frameon':False,'savefig.dpi':300,'savefig.bbox':'tight','savefig.pad_inches':.05,'pdf.fonttype':42})
B,O,P='#648FFF','#FE6100','#785EF0'; G='#8A8A8A'; K='#222222'
D=lambda f:list(csv.DictReader(open('data/'+f,encoding='utf-8-sig')))
def tag(ax,t,title,x=0): ax.set_title(title,loc='left',pad=7); ax.annotate(t,(x,1),xycoords='axes fraction',xytext=(-14,7),textcoords='offset points',fontsize=10,fontweight='bold',ha='right',va='baseline')
def save(f,n): f.savefig(f'figures/{n}.pdf'); f.savefig(f'figures/{n}.png'); plt.close(f)
def parse(fn,names):
    t=open('data/'+fn).read(); out={}
    for k in names:
        m=re.search(re.escape(k)+r'\s+(-?[\d.]+)\s+\[(-?[\d.]+), (-?[\d.]+)\]',t); out[k]=tuple(map(float,m.groups()))
    return out
# ---------- Fig 1
def fig1():
    f,(a,b)=plt.subplots(2,1,figsize=(7.2,6.3),height_ratios=[1.05,2.6],constrained_layout=True)
    a.set_xlim(0,100); a.set_ylim(0,30); a.axis('off'); tag(a,'a','Where a scoring choice enters')
    for x,t in ((0,'Sample with\nknown content'),(26.5,'Laboratory\nreport'),(53,'Marked\nresults'),(79.5,'One accuracy\nfigure')):
        a.add_patch(FancyBboxPatch((x+.6,17),19,9.5,boxstyle='round,pad=0.2,rounding_size=1.2',fc='#EEF2FF',ec=B,lw=.9)); a.text(x+10.1,21.7,t,ha='center',va='center')
    for x in (20.6,47.1,73.6): a.annotate('',(x+5.4,21.7),(x-.2,21.7),arrowprops=dict(arrowstyle='-|>',lw=1,color=K,shrinkA=0,shrinkB=0))
    for x,t in ((23.4,'Were candidates\ndisclosed?'),(49.9,'Not analysed: a miss?\nIsomer: right or wrong?\nFalse positive: a penalty?'),(76.4,'Count substances\nor laboratories?')):
        a.plot([x,x],[13.2,20.2],color=O,lw=.9); a.text(x,12.2,t,ha='center',va='top',fontsize=7.3,color=K,linespacing=1.35)
    I=parse('ice2025_1_output.txt',['B item, ANP excluded','A item, target reported (ANP = wrong)','C item, zero if any FP in sample','G lab, D but any MMC isomer accepted','D lab, all five targets','E lab, all targets and no FP','F lab, targets + caffeine, no FP'])
    U={r['definition']:[float(r[c]) for c in('pct','lo','hi')] for r in D('unodc_estimates.csv') if r['round']=='2025-1'}; UK=['item, ANP out','item','item, FP=0','lab all, isomer ok','lab all','lab all, no FP']; ks=list(I); [I.__setitem__(ks[n],tuple(U[k])) for n,k in enumerate(UK)]
    F=parse('fish_output.txt',['A recall, 5 disclosed compounds','D recall, 26 found by at least one participant','C recall, all 32','B recall, 27 undisclosed','F lab, all 32 found'])
    t=open('data/opcw_output.txt').read(); t=t[t.index('POOLED'):]; pt=dict((k,float(v)) for k,v in re.findall(r"'(\w+)': ([\d.]+)",t.split('\n')[0])); ci={k:(float(l),float(h)) for k,l,h in re.findall(r'lab-cluster 95% CI (\w+) ([\d.]+) ([\d.]+)',t)}
    C={k:(pt[k],)+ci[k] for k in ('reported','scored','scored_FP0','all_correct')}
    ii,ff=list(I.values()),list(F.values()); unit='s l'
    rows=[('Seized materials, UNODC 2025/1 (294 laboratories)',B,[('Substances, not-analysed excluded',ii[0],0),('Substances, not-analysed = missed (primary)',ii[1],0),('Substances, zero if the sample has a false positive',ii[2],0),('Laboratories with all five, isomers accepted',ii[3],1),('Laboratories with all five',ii[4],1),('Laboratories with all five, no false positive',ii[5],1),('Laboratories with all five and caffeine, no false positive',ii[6],1)]),
     ('Chemical weapons verification, OPCW, 13 tests (225 laboratory results)',O,[('Chemicals reported',C['reported'],0),('Chemicals scored',C['scored'],0),('Chemicals scored, zero if there is a false positive',C['scored_FP0'],0),('Laboratories with all scored, no false positive',C['all_correct'],1)]),
     ('Contaminants in fish, non-target trial (12 laboratories)',P,[('Compounds disclosed beforehand (5)',ff[0],0),('Compounds found by at least one laboratory (26)',ff[1],0),('All spiked compounds (32)',ff[2],0),('Compounds not disclosed (27)',ff[3],0),('Laboratories with all 32',ff[4],1)])]
    y=0; yt=[];yl=[]
    for h,c,rr in rows:
        b.text(-1,y,h,fontweight='bold',fontsize=7.6,va='center',ha='left',bbox=dict(fc='white',ec='none',pad=1)); y+=1
        for l,(v,lo,hi),u in rr:
            b.plot([lo,hi],[y,y],color=c,lw=1.6,alpha=.55,solid_capstyle='butt'); b.plot(v,y,'s' if u else 'o',ms=5.6,mfc='white' if u else c,mec=c,mew=1.4,clip_on=False,zorder=4)
            b.text(103,y,f'{v:.1f}',va='center',ha='left',fontsize=7); yt.append(y); yl.append(l); y+=1
        y+=.45
    b.set_yticks(yt,yl); b.set_ylim(y-.6,-.7); b.set_xlim(-1.5,101); b.set_xlabel('Accuracy (%), with 95% bootstrap interval'); b.grid(axis='y',visible=False); b.tick_params(axis='y',length=0); b.spines['left'].set_visible(False)
    tag(b,'b','One record, several accuracies')
    H=[plt.Line2D([],[],marker='o',ls='',color=G,ms=5.6,label='counted by substance'),plt.Line2D([],[],marker='s',ls='',mfc='white',mec=G,mew=1.4,ms=5.6,label='counted by laboratory')]
    b.legend(handles=H,loc='lower right',bbox_to_anchor=(1.0,1.0),ncol=2,borderaxespad=0.1,handletextpad=.3)
    save(f,'fig1')
# ---------- Fig 2
def fig2():
    src=open('code/ice_rounds.py').read(); g={}; exec(src[src.index('A=[('):src.index('U=collections')],g)
    A,OFF,N=g['A'],g['OFF'],g['N']; rds=list(N); f,(a,b)=plt.subplots(1,2,figsize=(7.2,3.5),width_ratios=[1.25,1],constrained_layout=True)
    val=collections.defaultdict(list); cnt=collections.Counter()
    for r,s,d in A: i=cnt[r,s]; cnt[r,s]+=1; n,x=OFF[r,s][i]; val[r].append((100*(N[r]-n-x)/N[r],d))
    lab={'Amfetamine':'Amphetamine','Methylenedioxypyrovalerone':'MDPV','Ethylnorpentylone':'Ethylnor-\npentylone'}
    for k,r in enumerate(rds):
        v=sorted(val[r]); 
        for m,(p,d) in enumerate(v): a.plot(k+(0 if m==0 else (-.17,.17,0)[m%3]),p,'o',ms=5,color=O if d=='3-MMC' else B,mec='white',mew=.6,zorder=3)
        p,d=v[0]; a.annotate(lab.get(d,d),(k,p),xytext=(0,{2:-17,3:-20}.get(k,-10)),textcoords='offset points',ha='center',fontsize=6.3,color=K,bbox=dict(fc='white',ec='none',pad=.5),zorder=2)
    a.set_xticks(range(7),[r.replace('-','/')+f'\n({N[r]})' for r in rds]); a.set_ylim(76,101); a.set_xlim(-.6,6.6); a.set_ylabel('Laboratories reporting the substance (%)'); a.set_xlabel('Round (number of laboratories)'); a.grid(axis='x',visible=False); tag(a,'a','Accuracy by substance; lowest one named')
    E=collections.defaultdict(dict)
    for r in D('unodc_estimates.csv'): E[r['round']][r['definition']]=float(r['pct'])
    R=[('Exclude not-analysed',lambda e:e['item, ANP out']-e['item']),('Count laboratories,\nnot substances',lambda e:e['lab all']-e['item']),('Then require no\nfalse positive',lambda e:e['lab all, no FP']-e['lab all']),('Or accept isomers',lambda e:e['lab all, isomer ok']-e['lab all'])]
    for y,(l,fn) in enumerate(R):
        for k,r in enumerate(rds): v=fn(E[r]); last=r=='2025-1'; b.plot(v,y+(0 if last else (-.2,-.1,.1,.2,.1,-.1)[k]),'o',ms=6 if last else 5,color=O if last else B,mec='white',mew=.6,zorder=4 if last else 3)
        v=fn(E['2025-1']); b.annotate(f'{v:+.1f}'.replace('-','\u2212'),(v,y),xytext=(0,14 if y in(0,2) else 8),textcoords='offset points',ha='center',fontsize=6.8,bbox=dict(fc='white',ec='none',pad=.6),zorder=6)
    b.axvline(0,color=K,lw=.8); b.set_yticks(range(4),[l for l,_ in R]); b.set_ylim(3.5,-.6); b.set_xlim(-21,21); b.set_xlabel('Change in accuracy (percentage points)'); b.grid(axis='y',visible=False); b.tick_params(axis='y',length=0); b.spines['left'].set_visible(False); tag(b,'b','Effect of each rule, seven rounds')
    f.legend(handles=[plt.Line2D([],[],marker='o',ls='',color=O,ms=6,label='round 2025/1 (panel a: 3-MMC, its lowest substance)'),plt.Line2D([],[],marker='o',ls='',color=B,ms=5,label='other substances (a) and other rounds (b)')],loc='outside lower center',ncol=2)
    save(f,'fig2')
# ---------- Fig 3
def fig3():
    src=open('code/fish_estimands.py').read(); ex=eval(re.search(r"dict\(zip\(.*?\)\)",src)[0])
    L=collections.defaultdict(dict)
    for r in D('fish_fig3_counts.csv'):
        if r['method']=='LC' and r['prep']=='Ref (provided)': L[r['participant']][r['type']]=int(r['found'])
    o=sorted(L,key=lambda l:L[l]['known']/5+L[l]['unknown']/27); assert len(o)==12
    f,(a,b)=plt.subplots(1,2,figsize=(7.2,3.7),width_ratios=[1.5,1],constrained_layout=True,sharey=True)
    for y,l in enumerate(o):
        k,u=100*L[l]['known']/5,100*L[l]['unknown']/27; a.plot([k,u],[y,y],color='#C9C9C9',lw=1.6,zorder=1); a.plot(k,y,'o',ms=6,color=O,clip_on=False,zorder=3); a.plot(u,y,'o',ms=6,color=B,zorder=3)
        n=L[l]['known']+L[l]['unknown']; b.plot(n,y+.17,'o',ms=5.6,color=G,zorder=3); b.plot(ex[l],y-.17,'D',ms=4.6,mfc='white',mec=K,mew=1.1,zorder=4)
    a.set_yticks(range(12),o); a.set_ylabel('Laboratory (code used in the source)'); a.set_xlim(-3,103); a.set_xlabel('Spiked compounds found (%)'); a.grid(axis='y',visible=False); b.grid(axis='y',visible=False); b.set_xscale('log'); b.set_xticks([1,3,10,30,100],['1','3','10','30','100']); b.minorticks_off(); b.set_xlim(.8,260); b.set_xlabel('Number of compounds reported (log scale)'); b.tick_params(axis='y',length=0)
    tag(a,'a','Same extract, disclosed or not'); tag(b,'b','Hits and extra reports',x=0.02)
    M=lambda c,l,m='o',**k:plt.Line2D([],[],marker=m,ls='',color=c,ms=6,label=l,**k)
    f.legend(handles=[M(O,'disclosed beforehand (5)'),M(B,'not disclosed (27)'),M(G,'spiked, found'),plt.Line2D([],[],marker='D',ls='',mfc='white',mec=K,ms=5.2,label='reported, not spiked')],loc='outside lower center',ncol=4,handletextpad=.3,columnspacing=1.6)
    save(f,'fig3')
# ---------- Fig 4
def fig4():
    R=D('reporting_codes.csv'); ids=[f'A{i}' for i in range(1,9)]; nm=['SECS','31P NMR AI','Multimodal LM','MolPuzzle','ACML','MACROS','NMR agent','NMR-Challenge']
    f,(a,b)=plt.subplots(1,2,figsize=(7.2,4.3),width_ratios=[1,1.55],constrained_layout=True)
    cl=['ChefNMR2','XCA','ML-ToF','Gas-phase IR']
    for y,l in enumerate(cl): a.text(1.25,8.6+y,'claim only, no human score',va='center',fontsize=6.5,color='#9A3B00',bbox=dict(fc='white',ec='none',pad=1))
    a.axhline(7.8,color='#777777',lw=.7,ls=(0,(3,2)))
    pe=[6,2,3,6,2,3,3,140]; ta=[20,7,16,6,140,None,15,112]
    for y in range(8):
        a.axhline(y,color='#E4E4E4',lw=.6,zorder=0)
        if pe[y]: a.plot(pe[y],y-.13,'o',ms=6.5,color=B,mfc='white' if y==6 else B,mew=1.4,zorder=3)
        if ta[y]: a.plot(ta[y],y+.13,'s',ms=5.4,color=O,zorder=2)
        if not pe[y]: a.text(1.25,y,'people: not found',va='center',fontsize=6.5,color='#555555',bbox=dict(fc='white',ec='none',pad=1))
        if not ta[y]: a.text(8,y,'tasks: not found',va='center',fontsize=6.5,color='#555555',bbox=dict(fc='white',ec='none',pad=1))
    a.set_xscale('log'); a.set_xticks([1,3,10,30,100],['1','3','10','30','100']); a.minorticks_off(); a.set_xlim(1,250); a.set_yticks(list(range(8))+[8.6,9.6,10.6,11.6],nm+cl); a.set_ylim(12.1,-.6); a.set_xlabel('Count (log scale)'); a.grid(axis='y',visible=False); a.tick_params(axis='y',length=0); tag(a,'a','Size of the human comparison')
    a.legend(handles=[plt.Line2D([],[],marker='o',ls='',color=B,ms=6.5,label='people'),plt.Line2D([],[],marker='o',ls='',mfc='white',mec=B,mew=1.4,ms=6.5,label='people, reused data'),plt.Line2D([],[],marker='s',ls='',color=O,ms=5.4,label='tasks')],loc='upper center',bbox_to_anchor=(.35,-.15),ncol=3,columnspacing=1,handletextpad=.2)
    col={2:'#2F55C8',1:'#B4C6FF',0:'#FFFFFF'}
    for i,r in enumerate(R):
        for j,k in enumerate(ids):
            v=int(r[k]); b.add_patch(Rectangle((j+.05,i+.06),.9,.88,fc=col[v],ec='#9AA5C4' if v==0 else col[v],lw=.6)); 
            if v==0: b.text(j+.5,i+.52,'\u2013',ha='center',va='center',color='#777777')
            if v==1: b.text(j+.5,i+.52,'part',ha='center',va='center',fontsize=6,color=K)
    b.set_xlim(0,8); b.set_ylim(12,0); b.set_yticks([i+.5 for i in range(12)],[r['item'] for r in R]); b.set_xticks([j+.5 for j in range(8)],nm,rotation=40,ha='right',rotation_mode='anchor'); b.grid(False); b.tick_params(length=0)
    for s in b.spines.values(): s.set_visible(False)
    tag(b,'b','What each paper states')
    b.legend(handles=[Rectangle((0,0),1,1,fc=col[v],ec='#9AA5C4',lw=.6,label=l) for v,l in ((2,'stated'),(1,'partly'),(0,'not found'))],loc='lower right',bbox_to_anchor=(1,1.0),ncol=3,columnspacing=1,handlelength=1,handletextpad=.4)
    save(f,'fig4')
# ---------- Fig 5
def fig5():
    src=open('code/secs_which_expert.py').read(); H=eval(re.search(r'H=(\[.*?\]);',src)[1]); f=plt.figure(figsize=(7.2,5.0),constrained_layout=True); gs=f.add_gridspec(2,2,width_ratios=[1,1.15],height_ratios=[1.25,1]); a=f.add_subplot(gs[0,0]); b=f.add_subplot(gs[0,1]); d=f.add_subplot(gs[1,:])
    c={'postdoc':O,'PhD student':B,'not stated':G}
    for y,(g,s) in enumerate(H): a.plot([0,100*s/20],[y,y],color=c[g],lw=2,zorder=2); a.plot(100*s/20,y,'o',ms=6.5,color=c[g],zorder=3); a.text(100*s/20+2.2,y,f'{s}/20',va='center',fontsize=7,zorder=5,bbox=dict(fc='white',ec='none',pad=.8))
    a.axvline(30,color=K,lw=1,ls=(0,(4,2))); a.text(30.8,5.62,'model, 6/20',fontsize=7,va='center'); a.set_yticks(range(6),[f'{i+1}   {t}' for i,t in enumerate(('>5 years','>5 years','not stated','>5 years','1 to 5 years','<1 year'))]); a.set_ylim(6,-.6); a.set_xlim(0,56); a.set_xlabel('Structures solved (%)'); a.set_ylabel('Chemist and years of experience'); a.grid(axis='y',visible=False); a.tick_params(axis='y',length=0); tag(a,'a','SECS: six chemists, 20 tasks')
    a.legend(handles=[plt.Line2D([],[],marker='o',ls='',color=v,ms=6,label=k) for k,v in c.items()],loc='upper center',bbox_to_anchor=(.45,-.2),ncol=3,columnspacing=1,handletextpad=.2)
    X=GL
    for y,(l,v,lo,hi) in enumerate(X): m='GPT' in l; co=P if m else '#009E73'; b.plot([lo,hi],[y,y],color=co,lw=1.8); b.plot(v,y,'o',ms=6.5,color=co); b.text(330,y,(f'{v:.2f}' if .1<=v<2 else f'{v:.1f}' if v>=2 else f'{v:.3f}') if v<10 else f'{v:.0f}',va='center',fontsize=7)
    b.axvline(1,color=K,lw=.9); b.set_xscale('log'); b.set_xticks([.01,.1,1,10,100],['0.01','0.1','1','10','100']); b.minorticks_off(); b.set_xlim(.03,300); b.set_yticks(range(len(X)),[x[0] for x in X]); b.set_ylim(len(X)-.25,-.6); b.set_xlabel('Odds ratio, model against students (log scale)'); b.grid(axis='y',visible=False); b.tick_params(axis='y',length=0); tag(b,'b','NMR-Challenge: 140 students')
    b.annotate('students better',(.97,.02),xycoords=('data','axes fraction'),xytext=(-4,0),textcoords='offset points',ha='right',fontsize=6.5,color='#555555'); b.annotate('model better',(1.03,.02),xycoords=('data','axes fraction'),xytext=(4,0),textcoords='offset points',ha='left',fontsize=6.5,color='#555555')
    Z=[('Three chemists',62.5,O,'o',True,'16'),('Three chemists, one molecule deleted later',66.67,O,'o',False,'15'),('Model, fine-tuned',46.25,B,'s',True,'16'),('Model, + 600 samples',56.25,B,'s',True,'16'),('Model, + 30,000 samples (headline)',65.0,B,'s',True,'16'),('Agent of the later paper (best of three)',71.11,P,'D',False,'15')]
    for y,(l,v,co,m,fill,n) in enumerate(Z): d.plot(v,y,m,ms=6.5,color=co,mfc=co if fill else 'white',mew=1.4,zorder=3); d.text(v+1.1,y,f'{v+1e-6:.1f}  (n = {n})',va='center',fontsize=7,bbox=dict(fc='white',ec='none',pad=.6))
    d.plot([60,66.67],[1,1],color=O,lw=2,zorder=2); d.plot(60,1,'o',ms=6.5,color=O,mfc='white',mew=1.4,zorder=3); d.text(58.9,1,'60.0',va='center',ha='right',fontsize=7)
    d.axvline(62.5,color=O,lw=1,ls=(0,(4,2)),zorder=1); d.set_yticks(range(6),[z[0] for z in Z]); d.set_ylim(5.6,-.6); d.set_xlim(40,82); d.set_xlabel('Top-1 accuracy (%)'); d.grid(axis='y',visible=False); d.tick_params(axis='y',length=0); tag(d,'c','One human data set, used in two papers')
    save(f,'fig5')
def flow():
    import json; c=json.load(open('search/flow_counts.json')); f,a=plt.subplots(figsize=(7.2,4.4),constrained_layout=True); a.set_xlim(0,100); a.set_ylim(0,100); a.axis('off')
    def box(x,y,w,h,t,fc='#EEF2FF',ec=B): a.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=0.3,rounding_size=1.2',fc=fc,ec=ec,lw=.9)); a.text(x+w/2,y+h/2,t,ha='center',va='center',linespacing=1.4,fontsize=7.6)
    def arr(p,q): a.annotate('',q,p,arrowprops=dict(arrowstyle='-|>',lw=1,color=K,shrinkA=0,shrinkB=0))
    box(2,82,44,14,f"Two database searches\n{c['records']:,} records"); box(54,82,44,14,f"Citations and full-text index search\n{c['extra_from_citations_and_fulltext_search']} further records")
    box(14,56,72,15,f"Rules applied to titles and abstracts left 1,375 of the 2,427 records\nFull texts: {c['epmc_fulltext_searchable_unique']} queried in Europe PMC, 194 downloaded and scanned; passages in 63 papers read")
    arr((24,81),(34,72.5)); arr((76,81),(66,72.5)); arr((50,55),(50,45.5)); box(24,31,52,13.5,'Papers that score people or claim human level\nin identifying chemical substances: 12'); arr((38,30),(27,20.5)); arr((62,30),(73,20.5))
    box(4,4,42,15.5,'Human scores reported: 8\n(seven separate sets of people)'); box(54,4,42,15.5,'Claim without a human score: 4',fc='#FFF1E8',ec=O); save(f,'figS1')
def glmm():
    t=open('third_party/LLM-NMR/glmm_output_SI.txt',encoding='utf-8').read(); out=[]
    for m in re.finditer(r'ANALYSIS ([A-Z]):([^\n]*)',t):
        body=t[m.end():m.end()+6000]; body=body[:body.index('Correlation of Fixed')] if 'Correlation of Fixed' in body else body
        for n,e,s in re.findall(r'^(solver_type\S*?(?:GPT-4o|o1|Student))\s+(-?[\d.]+)\s+([\d.]+)',body,re.M): out.append((m[1],m[2].strip(),n,float(e),float(s)))
    return out
if __name__=='__main__':
    g=glmm(); [print(x) for x in g]
    if '--glmm' in sys.argv: sys.exit()
    q=lambda A,n:next((math.exp(e),math.exp(e-1.96*s),math.exp(e+1.96*s)) for a,_,m,e,s in g if a==A and m.endswith(n))
    GL=[('GPT-4o against all 140',)+q('A','GPT-4o'),('GPT-4o against top 39*',)+q('B','GPT-4o'),('o1 against all 140',)+q('A','o1'),('o1 against top 39*',)+q('B','o1')]; print(GL)
    fig1();fig2();fig3();fig4();fig5();flow()
