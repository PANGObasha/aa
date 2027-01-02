import numpy as np,trips,fit2
from r1m import D,ema
from ex2 import Q,ent
y=np.array([ent.index(q['coin']) for q in Q]);n=len(Q)
def M(k,s,lag):return np.array([[ema(c,k,q['t']-lag*60000,s) for c in ent] for q in Q])
def E(lag):
    low=np.minimum.reduce([M(3,s,lag) for s in(204,521,(204*521)**.5)])
    return np.array([[D[c][3][int(q['t']//60000-D[c][0]//60000-1)] for c in ent] for q in Q])/(low*1.0217)-1
if __name__=='__main__':
    for lag in(0,1,2):
        V=M(2,520,lag);e=E(lag);r=[]
        for sl in range(108,130):
            L=M(1,sl,lag);r.append((sl,[int(fit2.score(V,L,e,y,20,(0,we,1-we)).sum()) for we in(0,.05,.1,.15,.2,.3)]))
        print('lag',lag,r)
    V=M(2,520,1);e=E(1)
    for sl in(116,117,118,119,120):
        L=M(1,sl,1);s=fit2.score(V,L,e,y,20,(0,.1,.9),ret=True);o=np.argsort(-s,1)
        print(sl,' '.join(('ok' if o[i,0]==y[i] else ent[o[i,0]]+'>')+Q[i]['coin'] for i in range(n)))
    L=M(1,118,1)
    for we in np.arange(0,.42,.02):
        s=fit2.score(V,L,e,y,20,(0,we,1-we));print(round(we,2),s.sum(),'misses',[Q[i]['coin']+trips.T(Q[i]['t']) for i in np.where(~s)[0]])
    for i,q in enumerate(Q):
        v=np.argsort(-V[i]);rk={c:int(np.where(v==c)[0][0])+1 for c in range(len(ent))};k=[c for c in np.argsort(-L[i]) if rk[c]<=26][:5]
        if y[i] not in k:k.append(y[i])
        sec=q['t']/1000%60
        print(q['coin'],trips.T(q['t']),' '.join(f"{ent[c]}({rk[c]}) {L[i,c]*1e4:.2f}/{e[i,c]*100:+.1f}" for c in k))
