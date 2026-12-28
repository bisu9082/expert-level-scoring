import sys; sys.path.insert(0,'code')
import csv,numpy as np
from figures import plt,tag,B,O,G,K
NM={'o1-preview': 'o1-preview', 'claude3.5': 'Claude 3.5 Sonnet', 'gpt-4o': 'GPT-4o', 'llama3.1-405b-instruct': 'Llama 3.1 405B', 'mistral-large-2-123b': 'Mistral Large 2', 'claude3': 'Claude 3 Opus', 'llama3.1-70b-instruct': 'Llama 3.1 70B', 'gpt-4': 'GPT-4', 'llama3-70b-instruct': 'Llama 3 70B', 'phi-3-medium-4k-instruct': 'Phi-3 Medium', 'gemma-2-9b-it': 'Gemma 2 9B', 'claude2': 'Claude 2', 'llama3.1-8b-instruct': 'Llama 3.1 8B', 'gemini-pro': 'Gemini Pro', 'llama3-8b-instruct': 'Llama 3 8B', 'gpt-3.5-turbo': 'GPT-3.5 Turbo', 'command-r+': 'Command R+', 'mixtral-8x7b-instruct': 'Mixtral 8x7B', 'gemma-1-1-7b-it': 'Gemma 1.1 7B', 'llama2-70b-chat': 'Llama 2 70B', 'llama2-13b-chat': 'Llama 2 13B', 'galactica_120b': 'Galactica 120B'}
r=[{k:(v if k=='model' else (v=='True' if v in('True','False') else float(v))) for k,v in x.items()} for x in csv.DictReader(open('data/chembench_gaps.csv'))]
v=np.median(np.array([[float(x[c]) for c in('person','task','residual')] for x in csv.DictReader(open('data/chembench_variance.csv'))]),0)
hw=lambda k,n:196*np.sqrt(v[0]/k+v[1]/n+v[2]/(k*n))
if __name__=='__main__':
    f=plt.figure(figsize=(7.2,6),constrained_layout=True); g=f.add_gridspec(2,2,width_ratios=[1,1.15],height_ratios=[1.25,1])
    a=f.add_subplot(g[:,0]); b=f.add_subplot(g[0,1]); c=f.add_subplot(g[1,1])
    sel=[x for x in r if x['one_version']][::-1]
    for y,x in enumerate(sel):
        col=G if x['any'] else (B if x['gap']>0 else O)
        a.plot([x['lo'],x['hi']],[y,y],color='#C9C9C9',lw=3,solid_capstyle='butt',zorder=2); a.plot(x['gap'],y,'o',ms=4.8,color=B if x['gap']>0 else O,mec='white',mew=.6,zorder=4); a.plot(x['best'],y,'D',ms=3.6,mfc='white',mec=B if x['best']>1e-6 else O,mew=1,zorder=4)
    a.axvline(0,color=K,lw=1.2,zorder=3); a.set_yticks(range(len(sel)),[NM.get(x['model'],x['model']) for x in sel],fontsize=7); a.set_ylim(-.8,len(sel)-.2); a.grid(axis='y',visible=False); a.set_xlabel('Model − chemists (points)'); tag(a,'a','22 models, 36 settings')
    h=[plt.Line2D([],[],marker='o',ls='',color=G,ms=5,label='against the mean chemist'),plt.Line2D([],[],marker='D',ls='',mfc='white',mec=G,ms=4,label='against the best chemist'),plt.Line2D([],[],color='#C9C9C9',lw=3,label='range over 36 settings')]
    a.legend(handles=h,loc='upper left',fontsize=6.4,borderaxespad=.2,frameon=True,facecolor='white',edgecolor='none',framealpha=1)
    ks=np.geomspace(1.6,40,200); ns=np.geomspace(5,500,200); N,Kk=np.meshgrid(ns,ks); Z=hw(Kk,N)
    from matplotlib.colors import BoundaryNorm,LinearSegmentedColormap
    lv=[0,5,7.5,10,15,20,30,60]; cm=LinearSegmentedColormap.from_list('b',['#F4F7FF','#1F3FA8'])
    b.contourf(N,Kk,Z,levels=lv,cmap=cm,norm=BoundaryNorm(lv,256)); cs=b.contour(N,Kk,Z,levels=lv[1:-1],colors='white',linewidths=.9)
    b.set_xscale('log'); b.set_yscale('log'); b.grid(False)
    for z in lv[1:-1]:
        n=[q for q in ns if hw(28,q)<=z]
        if n: b.text(n[0],28,f'±{z:g}',ha='center',va='center',fontsize=6.6,color='white' if z>=15 else K,bbox=dict(fc=cm(BoundaryNorm(lv,256)(z-.01)),ec='none',pad=.8))
    for l,k,n,d,dx,dy,ha in(('SECS +4.2',6,20,4.2,6,4,'left'),('Multimodal LM +2.5',3,16,2.5,7,3,'left'),('NMR agent +4.4',3,15,4.4,-7,-2,'right'),('$^{31}$P NMR AI +24.3',2,7,24.3,7,-3,'left')):
        b.plot(n,k,'o',ms=5.5,color=O,mec='white',mew=.9,zorder=6); 
        if l.startswith('NMR'): b.annotate(l,(n,k),xytext=(6,-10),textcoords='offset points',fontsize=6.6,color='white',bbox=dict(fc='#3D57B2',ec='none',pad=.8))
        else: b.annotate(l,(n,k),xytext=(dx,dy),textcoords='offset points',fontsize=6.6,ha=ha,color='white',bbox=dict(fc='#3D57B2',ec='none',pad=.8))
    b.set_xticks([5,10,20,50,100,200,500],['5','10','20','50','100','200','500']); b.set_yticks([2,3,6,10,20,40],['2','3','6','10','20','40']); b.minorticks_off(); b.set_xlabel('Tasks'); b.set_ylabel('People'); tag(b,'b','95% half-width of the gap (points)')
    for k,s,t in((3,':','3 people'),(6,'--','6 people'),(20,'-','20 people'),(1e9,'-','no limit')):
        c.plot(ns,hw(k,ns),ls=s,color=K if k<1e8 else O,lw=1.5,label=t)
    c.set_xscale('log'); c.set_xticks([5,10,20,50,100,200,500],['5','10','20','50','100','200','500']); c.minorticks_off(); c.set_ylim(0,52); c.set_xlabel('Tasks'); c.set_ylabel('95% half-width (points)'); c.legend(title='People tested',title_fontsize=7,loc='upper right'); tag(c,'c','More people cannot replace tasks')
    f.savefig('figures/Fig4.pdf'); f.savefig('figures/Fig4.png',dpi=300)
    print('SD comps',np.sqrt(v).round(3))
    for k,n in((3,16),(6,20),(1e9,16),(1e9,20),(6,100),(3,15),(2,7)): print(k,n,hw(k,n).round(1))
    for t in(5,10,15):
        for k in(3,6,20): 
            L=(t/196)**2-v[0]/k; print('target ±',t,'people',k,'tasks',None if L<=0 else int(np.ceil((v[1]+v[2]/k)/L)))
    s=np.array([9,8,5,4,3,2])/20; print('SECS person SD',s.std(ddof=1).round(3),'expected',np.sqrt(v[0]+v[2]/20).round(3)); s=np.array([9,10,11])/16; print('LM person SD',s.std(ddof=1).round(3),'expected',np.sqrt(v[0]+v[2]/16).round(3))
