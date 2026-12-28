"""Final figures, in the order of the manuscript. Run from the project root after gap_sensitivity.py and rule_interactions.py. Draws on the panels in figures.py."""
import re,os
src=open('code/figures.py',encoding='utf-8').read(); src=src[:src.index("if __name__=='__main__'")]
up=lambda m:f"fontsize={max(7.6,float(m[1])+.6):.1f}"
src=re.sub(r"fontsize=([\d.]+)",up,src).replace("'font.size':8","'font.size':8.6").replace("'axes.titlesize':8.5","'axes.titlesize':9.2").replace("'axes.labelsize':8","'axes.labelsize':8.6")
for k in ('xtick.labelsize','ytick.labelsize','legend.fontsize'): src=src.replace(f"'{k}':7",f"'{k}':7.8")
src=src.replace("'31P NMR AI','Multimodal LM','MolPuzzle'","'$^{31}$P NMR AI','Multimodal LM','MolPuzzle'")
def rep(fn,L):
    global src
    i=src.index('def '+fn+'('); j=src.find('\n# ------',i); j=len(src) if j<0 else j; t=src[i:j]
    for a,b in L: assert a in t,(fn,a); t=t.replace(a,b)
    src=src[:i]+t+src[j:]
# colours carry one meaning in all figures: people orange, AI blue, by substance green, by laboratory purple
rep('fig4',[("'o',ms=6.5,color=B,mfc='white' if y==6 else B","'o',ms=6.5,color=O,mfc='white' if y==6 else O"),("'s',ms=5.4,color=O,zorder=2","'s',ms=5.4,color=G,zorder=2"),("ls='',color=B,ms=6.5,label='people'","ls='',color=O,ms=6.5,label='people'"),("mec=B,mew=1.4,ms=6.5","mec=O,mew=1.4,ms=6.5"),("ls='',color=O,ms=5.4,label='tasks'","ls='',color=G,ms=5.4,label='tasks'"),("'What each paper states'","'Items stated'"),("            if v==1: b.text(","            if v==2 and (r['item'],k) in DIFF: b.text(j+.5,i+.52,'\u2260',ha='center',va='center',fontsize=8.5,color='white',fontweight='bold')\n            if v==1: b.text("),("    b.set_xlim(0,8);","    for i,r in enumerate(R): b.text(8.2,i+.52,f\"{sum(r[k]=='2' for k in ids)}/8\",ha='left',va='center',fontsize=7)\n    b.text(8.2,-.28,'stated',ha='left',va='center',fontsize=7)\n    b.set_xlim(0,8);"),("bbox_to_anchor=(1,1.0),ncol=3","bbox_to_anchor=(.93,1.0),ncol=3")])
rep('fig1',[("        for l,(v,lo,hi),u in rr:\n","        for l,(v,lo,hi),u in rr:\n            c='#785EF0' if u else '#009E73'\n"),("color=G,ms=5.6,label='counted by substance'","color='#009E73',ms=5.6,label='counted by substance'"),("mec=G,mew=1.4","mec='#785EF0',mew=1.4"),("loc='lower right',bbox_to_anchor=(1.0,1.0),ncol=2","loc='lower right',bbox_to_anchor=(1.0,.03),ncol=1"),("all five and caffeine","all five + caffeine")])
rep('fig2',[("fontsize=7.6,color=K,bbox=dict(fc='white',ec='none',pad=.5)","fontsize=6.4,color=K,bbox=dict(fc='white',ec='none',pad=.5)")])
exec(src)
DIFF={(r['item'],r['paper']) for r in D('reporting_differs.csv')}
import statistics as st
from scipy.stats import t as T
def save(f,n):
    n=NAME.get(n,n); f.savefig(f'figures/{n}.pdf'); f.savefig(f'figures/{n}.png'); os.path.isdir('latex/figs') and f.savefig(f'latex/figs/{n}.pdf'); plt.close(f)
NAME={'fig4':'Fig1','fig1':'old_fig1','fig3':'FigS2','fig2':'FigS3','figS1':'FigS1'}
mi=lambda s:s.replace('-','\u2212')
Q=collections.OrderedDict()
for r in D('gap_scores.csv'): Q.setdefault(r['paper'],[]).append((r['setting'],float(r['ai'])-float(r['human']),r['headline']=='1'))
AI,HU=B,O; col=lambda g:AI if g>.005 else (HU if g<-.005 else G)
M=lambda c_,l,**k:plt.Line2D([],[],marker='o',ls='',color=c_,ms=6.5,label=l,**k)
def zero(x,v=True): (x.axvline if v else x.axhline)(0,color=K,lw=1.3,zorder=2)
def bare(x): x.grid(axis='y',visible=False); x.tick_params(axis='y',length=0)
def order():
    f=plt.figure(figsize=(7.2,6.4),constrained_layout=True); gs=f.add_gridspec(2,2,height_ratios=[1,1.02],width_ratios=[1,1.05]); a,c,d=f.add_subplot(gs[0,0]),f.add_subplot(gs[0,1]),f.add_subplot(gs[1,:])
    for p,m,ls in (('31P NMR AI','s','-'),('NMR agent','D','--'),('Multimodal LM','o','-')):
        y=[g for _,g,_ in Q[p]]; a.plot(range(3),y,ls=ls,color='#9A9A9A',lw=1.3,zorder=2)
        for i,v in enumerate(y): a.plot(i,v,m,ms=7,color=col(v),mec='white',mew=.7,zorder=4)
    zero(a,False); a.set_xticks(range(3),['Top-1','Top-2','Top-5']); a.set_xlim(-.3,3.55); a.set_ylim(-12,29); a.set_ylabel('AI \u2212 people (points)'); a.set_xlabel('Guesses accepted'); a.grid(axis='x',visible=False)
    for t,y in (('$^{31}$P NMR AI\n(7 tasks)',18.6),('Multimodal LM\n(16 tasks)',-2.5),('NMR agent\n(15 tasks)',-8.9)): a.text(2.16,y,t,va='center',fontsize=7.6,linespacing=1.15,bbox=dict(fc='white',ec='none',pad=.4),zorder=3)
    tag(a,'a','Effect of top-k scoring')
    t=open('data/gap_output.txt').read(); rows=[]
    for k in ('Top-1','Top-2','Top-5'):
        m=re.search(rf'Multimodal LM {k} reported (\S+) \| one removed (\S+) to (\S+)',t); rows.append((k,float(m[1]),float(m[2]),float(m[3])))
    for k in ('Top-1','Top-2','Top-5'):
        m=re.search(rf'\nbest agent {k} .*gap (\S+) to (\S+)',t); rows.append((k,dict((s,g) for s,g,_ in Q['NMR agent'])[k],float(m[1]),float(m[2])))
    for k in ('Top-1','Top-2','Top-5'):
        m=re.search(rf'31P NMR AI {k} reported (\S+) \| one removed (\S+) to (\S+)',t); rows.append((k,float(m[1]),float(m[2]),float(m[3])))
    Y=[0,1,2,3.9,4.9,5.9,7.8,8.8,9.8]
    for y,(l,g,lo,hi) in zip(Y,rows): c.plot([lo,hi],[y,y],color='#B5B5B5',lw=5,solid_capstyle='butt',zorder=2); c.plot(g,y,'o',ms=7,color=col(g),mec='white',mew=.7,zorder=4)
    zero(c); c.set_yticks(Y,[r[0] for r in rows]); c.set_ylim(10.4,-1.05); c.set_xlim(-17,48); c.set_xlabel('AI \u2212 people (points)'); bare(c); tag(c,'b','One task removed: possible range')
    for y,s in ((-.62,'Multimodal LM'),(3.28,'NMR agent'),(7.18,'$^{31}$P NMR AI')): c.text(47,y,s,fontsize=7.8,fontweight='bold',va='center',ha='right',bbox=dict(fc='white',ec='none',pad=.6),zorder=5)
    o=['SECS','NMR agent','Multimodal LM','31P NMR AI','MolPuzzle','ACML']; what={'SECS':'people counted','NMR agent':'guesses accepted','Multimodal LM':'guesses accepted','31P NMR AI':'guesses accepted','ACML':'isomer type, spectrum','MolPuzzle':'metric'}
    for y,p in enumerate(o):
        g=[v for _,v,_ in Q[p]]; d.plot([min(g),max(g)],[y,y],color='#C9C9C9',lw=2,zorder=1)
        for _,v,h in Q[p]: d.plot(v,y,'o',ms=7.4 if h else 5.8,color=col(v),mec=K if h else 'white',mew=1.1 if h else .6,zorder=5 if h else 4)
        d.text(43,y,mi(f'{min(g):+.1f} to {max(g):+.1f}').replace('+0.0','0'),va='center',fontsize=7.6)
    zero(d); [d.axhline(h,color='#9A9A9A',lw=.8,ls=':') for h in (2.5,4.5)]; d.set_yticks(range(6),[('$^{31}$P NMR AI' if p[:3]=='31P' else p)+': '+what[p] for p in o]); d.set_ylim(5.6,-.6); d.set_xlim(-72,40); d.set_xlabel('AI \u2212 people (points)'); bare(d)
    d.text(-70,1,'order changes',fontsize=8,style='italic',va='center',bbox=dict(fc='white',ec='none',pad=.6)); d.text(-70,5,'other tasks',fontsize=8,style='italic',va='center',bbox=dict(fc='white',ec='none',pad=.6)); d.text(-70,3,'order holds',fontsize=8,style='italic',va='center',bbox=dict(fc='white',ec='none',pad=.6)); tag(d,'c','Every published setting with both scores, six papers')
    f.legend(handles=[M(AI,'AI ahead'),M(HU,'people ahead'),M(G,'level'),plt.Line2D([],[],marker='o',ls='',mfc='white',mec=K,mew=1.1,ms=6.5,label='main setting (c)'),plt.Line2D([],[],color='#B5B5B5',lw=5,label='range consistent with published totals (b)')],loc='outside lower center',ncol=5,handletextpad=.5,columnspacing=1.0,handlelength=1.3); save(f,'Fig2')
def people():
    H=eval(re.search(r'H=(\[.*?\]);',open('code/secs_which_expert.py').read())[1]); f=plt.figure(figsize=(7.2,6.1),constrained_layout=True); gs=f.add_gridspec(2,2,height_ratios=[1.12,1],width_ratios=[1,1.12]); a,b,d,e=f.add_subplot(gs[0,0]),f.add_subplot(gs[0,1]),f.add_subplot(gs[1,0]),f.add_subplot(gs[1,1])
    mk={'postdoc':'D','PhD student':'o','not stated':'s'}
    for y,(g,s) in enumerate(H): a.plot([0,5*s],[y,y],color='#C9C9C9',lw=2,zorder=2); a.plot(5*s,y,mk[g],ms=7,color=col(30-5*s),mec='white',mew=.7,zorder=3); a.text(5*s+2.6,y,f'{s}',va='center',fontsize=7.8,zorder=5,bbox=dict(fc='white',ec='none',pad=.8))
    a.axvline(30,color=K,lw=1.1,ls=(0,(4,2))); a.text(31,5.1,'model, 6',fontsize=7.8,va='center'); a.set_yticks(range(6),['>5 years','>5 years','not stated','>5 years','1 to 5 years','<1 year']); a.set_ylim(5.6,-.6); a.set_xlim(0,56); a.set_xlabel('Structures solved (%), number shown'); a.set_ylabel('Experience of each chemist'); bare(a); tag(a,'a','SECS: six chemists, 20 tasks')
    a.legend(handles=[plt.Line2D([],[],marker=m,ls='',color=G,ms=6.5,label=k) for k,m in mk.items()],loc='upper center',bbox_to_anchor=(.42,-.2),ncol=3,columnspacing=.9,handletextpad=.1)
    grp=[('All six',[9,8,5,4,3,2]),('Over five years (3)',[9,8,4]),('Postdocs (2)',[9,8]),('PhD students (3)',[4,3,2])]
    b.axvspan(-20,20,color='#EFEFEF',lw=0,zorder=0); b.axvspan(-15,15,color='#D3E3F7',lw=0,zorder=0); [b.axvline(x,color='#6E6E6E',lw=.8,ls=(0,(3,2)),zorder=1) for x in(-20,-15,15,20)]
    for y,(l,v) in enumerate(grp):
        v=[5*x for x in v]; n=len(v); m=30-st.mean(v); q=T.ppf(.95,n-1)*st.stdev(v)/n**.5; b.plot([m-q,m+q],[y,y],color=col(m),lw=2.2,zorder=3); b.plot(m,y,'o',ms=7.5,color=col(m),mec='white',mew=.7,zorder=4); b.annotate(mi(f'{m:+.1f}'),(m,y),xytext=(0,7),textcoords='offset points',ha='center',fontsize=7.8)
    zero(b); b.set_yticks(range(4),[l for l,_ in grp]); b.set_ylim(3.6,-1.05); b.set_xlim(-32,28); b.set_xlabel('SECS \u2212 chemists (points)'); bare(b)
    b.text(0,-.8,'margin \u00b115',ha='center',fontsize=7.6,bbox=dict(fc='#D3E3F7',ec='none',pad=.6),zorder=5); b.text(-20.8,-.8,'\u00b120',ha='right',fontsize=7.6); tag(b,'b','SECS against groups of the same six')
    for y,(l,v,lo,hi) in enumerate(GL):
        co=G if lo<1<hi else (AI if v>1 else HU); d.plot([lo,hi],[y,y],color=co,lw=2.2); d.plot(v,y,'o',ms=7.5,color=co,mec='white',mew=.7,zorder=4); d.annotate((f'{v:.0f}' if v>=10 else f'{v:.1f}' if v>=2 else f'{v:.2f}' if v>.1 else f'{v:.3f}'),(v,y),xytext=(0,7),textcoords='offset points',ha='center',fontsize=7.8,bbox=dict(fc='white',ec='none',pad=.5),zorder=6)
    d.axvline(1,color=K,lw=1.3,zorder=1); d.set_xscale('log'); d.set_xticks([.1,1,10,100],['0.1','1','10','100']); d.minorticks_off(); d.set_xlim(.03,300); d.set_yticks(range(4),[x[0] for x in GL]); d.set_ylim(3.5,-1.3); d.set_xlabel('Odds ratio, model against students'); bare(d); tag(d,'c','NMR-Challenge: 140 students')
    d.text(.85,-1.05,'students better',ha='right',fontsize=7.6,color='#555555'); d.text(1.2,-1.05,'model better',fontsize=7.6,color='#555555')
    PN=D('secs_panels.csv'); off=collections.Counter(); tot=collections.Counter(r['size'] for r in PN); ps=collections.Counter(r['size'] for r in PN if r['pass_20']=='1')
    for r in sorted(PN,key=lambda r:float(r['gap'])):
        k_=(r['size'],round(float(r['gap']),2)); n_=sum(1 for q in PN if (q['size'],round(float(q['gap']),2))==k_); x=int(r['size'])+(off[k_]-(n_-1)/2)*.17; off[k_]+=1; g=float(r['gap']); e.plot(x,g,'o',ms=5.2,color=col(g),mfc=col(g) if r['pass_20']=='1' else 'white',mew=1.2,zorder=3)
    for n_ in range(2,7): e.text(n_,21.3,f"{ps[str(n_)]}/{tot[str(n_)]}",ha='center',va='center',fontsize=7.8)
    zero(e,False); e.set_xlim(1.5,6.5); e.set_ylim(-15,24); e.set_xticks(range(2,7)); e.set_yticks([-10,0,10,20][:3]); e.set_xlabel('Chemists in the panel'); e.set_ylabel('SECS \u2212 chemists (points)'); e.grid(axis='x',visible=False); tag(e,'d','All panels; equivalent at \u00b120')
    f.legend(handles=[M(AI,'AI ahead'),M(HU,'people ahead'),M(G,'level or no clear difference'),plt.Line2D([],[],marker='o',ls='',mfc='white',mec=K,mew=1.2,ms=5.5,label='open: equivalence not shown (d)')],loc='outside lower center',ncol=4,columnspacing=1.1,handletextpad=.3); save(f,'Fig3')
def rules():
    C={(r['round'],r['unit'],r['isomer'],r['not_run'],r['false_positive']):float(r['pct']) for r in D('rule_combinations.csv')}; RD=sorted({k[0] for k in C}); X='2025-1'; V=lambda q,u,i='exact',n='miss',p='ignored':C[q,u,i,n,p]; SU,LA='#009E73',P
    f,((a,b),(c,d))=plt.subplots(2,2,figsize=(7.2,6.5),constrained_layout=True)
    y=[V(X,'substance'),V(X,'substance','positional')]; a.plot([0,1],y,'-o',color=SU,lw=2.4,ms=8,mec='white',mew=.8,zorder=5)
    for q in RD:
        z=[V(q,'laboratory'),V(q,'laboratory','positional')]; h=q==X; a.plot([0,1],z,'-s' if h else '-',color=LA if h else '#C6BDF2',lw=2.4 if h else 1.3,ms=7.5,mec='white',mew=.8,zorder=4 if h else 2)
    for x,v,dy in ((0,y[0],7),(1,y[1],7),(0,V(X,'laboratory'),-14),(1,V(X,'laboratory','positional'),-14)): a.annotate(f'{v:.1f}',(x,v),xytext=(0,dy),textcoords='offset points',ha='center',fontsize=7.8,zorder=6,bbox=dict(fc='white',ec='none',pad=.3))
    a.text(.5,98.6,'by substance: +3.5',ha='center',fontsize=7.8); a.text(.5,80.2,'by laboratory: +17.3',ha='left',fontsize=7.8); a.text(-.27,85.2,'other six rounds,\nby laboratory',fontsize=7.6,va='center',color='#5B47C4'); a.set_xticks([0,1],['exact isomer\nrequired','positional isomer\naccepted']); a.set_xlim(-.3,1.3); a.set_ylim(72.5,101.5); a.set_ylabel('Accuracy (%)'); a.grid(axis='x',visible=False); tag(a,'a','Round 2025/1: one rule, two units')
    for l,kw,m,co in (('false positive penalised',dict(p='penalised'),'^','#D55E9B'),('tests not run left out',dict(n='excluded'),'D',G),('positional isomer accepted',dict(i='positional'),'o',K)):
        for q in RD:
            x_,y_=(abs(V(q,u,**kw)-V(q,u)) for u in('substance','laboratory'))
            if x_>1e-9: b.plot(x_,y_,m,ms=7,color=co,mec='white',mew=.7,zorder=4)
        b.plot([],[],m,ms=6.5,color=co,label=l)
    for r in (1,2,5): b.plot([0,4],[0,4*r],color='#9A9A9A',lw=.9,ls='-' if r==1 else ':',zorder=1)
    for r,x_,y_ in ((1,3.8,4.2),(2,3.8,8.1),(5,2.62,14.1)): b.text(x_,y_,f'\u00d7{r}',fontsize=7.8,color='#555555',ha='right',va='bottom')
    b.set_xlim(0,4); b.set_ylim(0,22.5); b.set_yticks(range(0,21,5)); b.set_xlabel('Effect by substance (points)'); b.set_ylabel('Effect by laboratory (points)'); b.legend(loc='upper left',handletextpad=.2,borderaxespad=.1); tag(b,'b','Size of each effect, seven rounds')
    EX={r['round']:float(r['expected_if_independent']) for r in D('unodc_expected.csv')}
    for i,q in enumerate(RD):
        e=EX[q]; o=V(q,'laboratory'); s=V(q,'substance'); c.plot([i,i],[e,s],color='#C9C9C9',lw=1.6,zorder=1); c.plot(i,s,'o',ms=7,color=SU,mec='white',mew=.7,zorder=3); c.plot(i,e,'_',ms=13,mew=2.2,color=K,zorder=4); c.plot(i,o,'s',ms=6.5,color=LA,mec='white',mew=.7,zorder=3)
    c.set_xticks(range(7),[q.replace('-','/')[2:] for q in RD]); c.set_ylim(69,101); c.set_ylabel('Accuracy (%)'); c.set_xlabel('Round (year/number)'); c.grid(axis='x',visible=False); c.legend(handles=[plt.Line2D([],[],marker='o',ls='',color=SU,ms=6.5,label='by substance'),plt.Line2D([],[],marker='s',ls='',color=LA,ms=6.5,label='by laboratory'),plt.Line2D([],[],marker='_',ls='',color=K,ms=11,mew=2.2,label='by laboratory, if misses\nwere independent')],loc='lower left',handletextpad=.3); tag(c,'c','A whole panel is harder to complete')
    for i,q in enumerate(RD):
        for (qq,u,iso,n,p),v in C.items():
            if qq==q and iso!='formula' and (q==X or iso=='exact'): co=SU if u=='substance' else LA; d.plot(i+(-.17 if u=='substance' else .17),v,'o' if u=='substance' else 's',ms=5.6,color=co,mfc=co if iso=='exact' else 'white',mec=co,mew=1.2,zorder=3 if iso=='exact' else 4)
    d.set_xticks(range(7),[q.replace('-','/')[2:] for q in RD]); d.set_ylim(69,101); d.set_ylabel('Accuracy (%)'); d.set_xlabel('Round (year/number)'); d.grid(axis='x',visible=False); tag(d,'d','All 16 combinations of four rules')
    d.legend(handles=[plt.Line2D([],[],marker='o',ls='',color=SU,ms=6,label='by substance'),plt.Line2D([],[],marker='s',ls='',color=LA,ms=6,label='by laboratory'),plt.Line2D([],[],marker='o',ls='',mfc='white',mec=K,ms=6,label='open: isomer accepted')],loc='lower left',handletextpad=.2); save(f,'Fig5')
g_=glmm(); q_=lambda A,n:next((math.exp(e),math.exp(e-1.96*s),math.exp(e+1.96*s)) for a,_,m,e,s in g_ if a==A and m.endswith(n))
GL=[('GPT-4o, all 140',)+q_('A','GPT-4o'),('GPT-4o, top 39*',)+q_('B','GPT-4o'),('o1, all 140',)+q_('A','o1'),('o1, top 39*',)+q_('B','o1')]
def records():
    t=open('data/opcw_output.txt').read(); t=t[t.index('POOLED'):]; pt=dict((k,float(v)) for k,v in re.findall(r"'(\w+)': ([\d.]+)",t.split('\n')[0])); ci={k:(float(l),float(h)) for k,l,h in re.findall(r'lab-cluster 95% CI (\w+) ([\d.]+) ([\d.]+)',t)}
    F=list(parse('fish_output.txt',['D recall, 26 found by at least one participant','C recall, all 32','F lab, all 32 found']).values()); O_=lambda k:(pt[k],)+ci[k]; SU,LA='#009E73',P
    U={r['definition']:tuple(float(r[c]) for c in('pct','lo','hi')) for r in D('unodc_estimates.csv') if r['round']=='2025-1'}
    f,(a,b)=plt.subplots(1,2,figsize=(7.2,4.3),width_ratios=[1.35,1],constrained_layout=True)
    B_=[('Drug testing, UNODC 2025/1',[('substances found',U['item'],0),('laboratories with all five',U['lab all'],1),('and no false positive',U['lab all, no FP'],1)]),('Chemical weapons, OPCW, 13 tests',[('chemicals reported',O_('reported'),0),('chemicals scored',O_('scored'),0),('and no false positive',O_('scored_FP0'),0),('results complete, no false positive',O_('all_correct'),1)]),('Contaminants in fish, 12 laboratories',[('of 26 found by at least one',F[0],0),('of all 32 spiked',F[1],0),('laboratories with all 32',F[2],1)])]
    y=0; yt=[]; yl=[]
    for h,rr in B_:
        a.text(0,y,h,fontweight='bold',fontsize=7.8,va='center',bbox=dict(fc='white',ec='none',pad=.8),zorder=5); y+=1
        for l,(v,lo,hi),u in rr: c=LA if u else SU; a.plot([lo,hi],[y,y],color=c,lw=1.8,alpha=.55); a.plot(v,y,'s' if u else 'o',ms=6.2,color=c,mec='white',mew=.7,clip_on=False,zorder=4); a.text(103,y,f'{v:.1f}',va='center',fontsize=7.8); yt.append(y); yl.append(l); y+=1
        y+=.4
    a.set_yticks(yt,yl); a.set_ylim(y-.6,-.7); a.set_xlim(-2,101); a.set_xlabel('Accuracy (%), 95% interval'); bare(a); tag(a,'a','One record, several accuracies')
    C={(r['unit'],r['isomer'],r['not_run'],r['false_positive']):float(r['pct']) for r in D('rule_combinations.csv') if r['round']=='2025-1'}; ef=lambda u:C[u,'exact','miss','ignored']-C[u,'exact','miss','penalised']
    q=open('data/opcw_rules_output.txt').read(); g=lambda k:[abs(float(v)) for v in re.search(k+r': chemical (\S+) laboratory (\S+)',q).groups()]; Z=[('UNODC 2025/1:\nfalse positive',[ef('substance'),ef('laboratory')]),('OPCW:\nfalse positive',g('OPCW false positive')),('OPCW: evidence\nrequired',g('OPCW evidence rule'))]
    for y,(l,(s_,l_)) in enumerate(Z):
        b.plot([s_,l_],[y,y],color='#C9C9C9',lw=2,zorder=1); b.plot(s_,y,'o',ms=7.5,color=SU,mec='white',mew=.7,zorder=3); b.plot(l_,y,'s',ms=7,color=LA,mec='white',mew=.7,zorder=3)
        b.annotate(f'{s_:.1f}',(s_,y),xytext=(0,8),textcoords='offset points',ha='center',fontsize=7.8); b.annotate(f'{l_:.1f}',(l_,y),xytext=(0,-15),textcoords='offset points',ha='center',fontsize=7.8)
    b.set_yticks(range(3),[z[0] for z in Z]); b.set_ylim(2.6,-.6); b.set_xlim(-1.4,14); b.set_xticks([0,5,10]); b.set_xlabel('Accuracy lost under the rule (points)'); bare(b); tag(b,'b','The unit can enlarge or shrink a rule')
    f.legend(handles=[plt.Line2D([],[],marker='o',ls='',color=SU,ms=6.5,label='by substance or chemical'),plt.Line2D([],[],marker='s',ls='',color=LA,ms=6.5,label='by laboratory or result')],loc='outside lower center',ncol=2); save(f,'FigS4')
fig4(); order(); people(); rules(); records(); fig3(); fig2(); flow()
