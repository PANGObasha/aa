import numpy as np,trips,fit2
from ex3 import M,Q,ent,y,n,E
from r1m import D,W
def wn(n_,span):
    al=2/(span+1);x=al*(1-al)**np.arange(n_-1,-1,-1);x[0]=(1-al)**(n_-1);return x/x.sum()
V=M(2,520,1)
def top(sc,V,keep=24):
    r=[]
    for i in range(n):
        k=np.argsort(-V[i])[:keep];r.append(sc[i,y[i]]/max(sc[i,c] for c in k if c!=y[i])-1)
    return np.array(r)
print('margin of the placed coin over the best other one, %; negative = miss. second of the minute shown')
print('sec   ',' '.join('%6.0f'%(q['t']/1000%60) for q in Q));print('coin  ',' '.join('%6s'%q['coin'] for q in Q))
# real span s, window ceil(s), newest candle e-lag
for lag in(0,1,2):
    for s in(116.5,117,117.5,118,118.01,118.5,119,119.5,120):
        nn=int(np.ceil(s));w=wn(nn,s);L=np.zeros((n,len(ent)))
        for i,q in enumerate(Q):
            for j,c in enumerate(ent):
                e=int(q['t']//60000-D[c][0]//60000)-lag;L[i,j]=w@D[c][1][e-nn:e]
        m=top(L,V)*100;print(lag,s,(m>0).sum(),' '.join('%6.1f'%x for x in m))
