"""Recover per-participant counts from Fig. 3 of Duerig et al. 2023 (CC BY 4.0).
Bar heights must be k/N (LC: 27 unknown, 5 known; GC: 14, 5), so pixels snap to integers."""
import sys,csv,statistics as st
import numpy as np
from PIL import Image
from scipy import ndimage as nd
A=np.asarray(Image.open(sys.argv[1]).convert('RGB')).astype(int); H,W,_=A.shape
R,G,B=A[...,0],A[...,1],A[...,2]
sal=(R>220)&(abs(G-120)<30)&(abs(B-110)<35); blu=(R<50)&(abs(G-50)<35)&(B>170)
k=W/2358
Y={'LC':(1427*k,807*k),'GC':(724*k,101*k)}   # pixel rows of 0 and 100 %
N={('LC','unknown'):27,('LC','known'):5,('GC','unknown'):14,('GC','known'):5}
labs={'LC':[('In-house',l,x) for l,x in zip('B C D F H I K1 K2 M O'.split(),[167,232,296,360,488,552,616,680,744,808])]+
 [('Ref (provided)',l,x) for l,x in zip('A B C D E F I K L M N O'.split(),[904,969,1032,1097,1160,1224,1416,1480,1544,1608,1672,1736])]+
 [('Ref (pcp)',l,x) for l,x in zip('A K N'.split(),[1831,1895,1959])],
 'GC':[('In-house','G',424)]+[('Ref (provided)',l,x) for l,x in zip('GHNO',[1288,1352,1672,1736])]+[('Ref (pcp)','N',1959)]}
out=[];worst=0
for m in labs:
    y0,y1=Y[m]
    for prep,l,x in labs[m]:
        for typ,mask,dx in(('unknown',sal,-15),('known',blu,15)):
            c=int((x+dx)*k); col=mask[int(y1)-12:int(y0)+3,c-6:c+7].mean(1)>.5
            if col.any(): top=np.argmax(col)+int(y1)-12-2.5*k; pct=100*(y0-top)/(y0-y1)
            else: pct=0
            n=N[m,typ]; kk=round(pct*n/100); err=abs(pct-100*kk/n); worst=max(worst,err*n/100)
            out.append((m,prep,l,typ,kk,n,round(pct,2)))
print('worst distance to an integer count (0.5 = ambiguous):',round(worst,3))
csv.writer(open(sys.argv[2],'w')).writerows([('method','prep','participant','type','found','n','pixel_pct')]+out)
for m in('LC','GC'):
    for p in('In-house','Ref (provided)','Ref (pcp)'):
        for t in('known','unknown'):
            v=[100*o[4]/o[5] for o in out if o[0]==m and o[1]==p and o[3]==t]
            print(m,p,t,f'{st.mean(v):.0f} ± {st.stdev(v) if len(v)>1 else 0:.0f} median {st.median(v):.0f} n={len(v)}')
