import numpy as np,trips,fit2
from s119 import G,A0,R,y,t,ent
M=1795650000000
new=['VVV','MON','USELESS','PONS'];old=[c for c in ent if c not in new]
S=[60,75,90,100,105,110,114,116,117,118,119,120,121,122,124,128,135,150,165,180,200,225,240,270,300]
g=t<M;RR=[r for r,q in zip(R,g) if q];yo=np.array([old.index(r['coin']) for r in RR])
print('before 26 Nov, list without',new,len(RR));print(' '.join('%d:%.2f'%(s,fit2.score(*fit2.prep(G,A0,RR,old,119,s),yo,24,(0,0,1)).mean()) for s in S))
g=t>=M;RR=[r for r,q in zip(R,g) if q];ya=y[g];print('after',len(RR));print(' '.join('%d:%.2f'%(s,fit2.score(*fit2.prep(G,A0,RR,ent,119,s),ya,24,(0,0,1)).mean()) for s in S))
# volume span / keep on all, with the exact-volume candles
g=t>=M
for sv in(60,119,240,520,1440):
    V,L,E=fit2.prep(G,A0,RR,ent,sv,119);print('volume span',sv,' '.join('%d:%.3f'%(k,fit2.score(V,L,E,ya,k,(0,0,1)).mean()) for k in(8,10,12,14,16,18,20,22,24,26,28,30,35,40,57)))
V,L,E=fit2.prep(G,A0,RR,ent,119,119)
for w in((0,0,1),(0,.05,.95),(0,.1,.9),(0,.15,.85),(0,.2,.8),(.05,0,.95),(.1,0,.9),(.2,0,.8)):print(w,fit2.score(V,L,E,ya,24,w).mean().round(3))
# misses: margin and how good the data is
s=fit2.score(V,L,E,None,24,(0,0,1),ret=True);k=s.argmax(1);j=np.arange(len(k));m=k!=ya
mg=L[j,k]/L[j,ya]-1;print('misses',m.sum(),'within 5%%: %d, 5-10%%: %d, 10-20%%: %d, over 20%%: %d'%((mg[m]<.05).sum(),((mg[m]>=.05)&(mg[m]<.1)).sum(),((mg[m]>=.1)&(mg[m]<.2)).sum(),(mg[m]>=.2).sum()))
import ok
hv=lambda c:ok.load(c) is not None
for q in np.where(m&(mg>=.1))[0]:print(trips.T(RR[q]['t']),'bought',ent[ya[q]],'rule',ent[k[q]],'%.0f%%'%(mg[q]*100),'leader readiness %.1f%%'%(E[q,k[q]]*100),'' if hv(ent[k[q]]) and hv(ent[ya[q]]) else 'no 1m shape for one of them')
