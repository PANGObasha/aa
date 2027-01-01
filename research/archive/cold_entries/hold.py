# final setup scored three ways; plus a hand-computed check of trade()
import io,contextlib
import sim2
from sim2 import *
k=ok[0];sv={x:F[x][k].copy() for x in 'ohlc'};L0=Lh[k].copy();U0=U4[k].copy()
F['o'][k,:4]=[100,100,97,97];F['h'][k,:4]=[100,100,97,101];F['l'][k,:4]=[100,97,97,97];F['c'][k,:4]=[100,97,97,100];Lh[k,:4]=.01;U4[k,:4]=1e9
j,g,pk,w,ad,op=trade(k,0,4);p0=100*(1+SL);b=p0*(1-(A0+W0*INI+B0*.01));n0=INI/p0;c=INI+1.33*n0*b;s=c/(2.33*n0)*(1+TP0-TP1*c)
assert (j,ad,op)==(3,1,False) and abs(g-(2.33*n0*s*(1-MK)-c-INI*TK-1.33*n0*b*MK))<1e-12,(j,ad,g);print('self-check ok')
for x in 'ohlc':F[x][k]=sv[x]
Lh[k]=L0;U4[k]=U0
VR=np.argsort(np.argsort(-nz(VO(1440)),0),0);top=np.where(VR<15,nz(LR(180)),-1).argmax(0);d=top[ix]==who
Y=np.where(VR<15,nz(LR(180)),-1);r3=(Y[:,ix]>Y[who,ix]).sum(0)<3
print('final setup at trip starts: top1',d[tr].mean().round(3),d[~tr].mean().round(3),'top3',r3[tr].mean().round(3),r3[~tr].mean().round(3))
for m in range(2,12):
    q=np.array([int(U(x)[:2])==m for x in t]);print(m,q.sum(),d[q].mean().round(2),end=' | ')
# per coin recall/precision at starts
print();from collections import Counter
W=Counter(who);P=Counter(top[ix]);H=Counter(who[d])
print('coin: starts recall precision',[(cs[k],W[k],round(H[k]/W[k],2),round(H[k]/max(P[k],1),2)) for k,_ in W.most_common(20)])
# what the simulation holds vs what the wallet holds
hw=np.full(N,-1);cur={}
for o in seq:
    c=o['coin']
    if c not in cs:continue
    if o['side']=='B':cur.setdefault(c,o['t'])
    elif abs(o['psize']-o['q'])<1e-6*max(1,o['psize']) and c in cur:hw[int((cur.pop(c)-T0)//M):int((o['t1']-T0)//M)+1]=cs.index(c)
V=VO(1440);R=np.full(V.shape,99);R[ok]=np.argsort(np.argsort(-nz(V[ok]),0),0);base=np.where((R<15)&GOOD,LR(180),-1).argmax(0)
i=S0;hs=np.full(N,-1)
while i<N-1:
    k=base[i]
    if not(GOOD[k,i] and GOOD[k,i+1] and DIST[k,i]<=.0195):i+=1;continue
    j=trade(k,i+1,N)[0];hs[i+1:j+1]=k;i=j
a=slice(S0,N);both=(hw[a]>=0)&(hs[a]>=0);eqq=both&(hw[a]==hs[a]);print('same coin while both hold',(eqq.sum()/both.sum()).round(3),'recall of wallet held time',(eqq.sum()/(hw[a]>=0).sum()).round(3),'chance',sum(((hw[a]==k)&both).sum()*((hs[a]==k)&both).sum() for k in range(len(cs)))/both.sum()**2)
