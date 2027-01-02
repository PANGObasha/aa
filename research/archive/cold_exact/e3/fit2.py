import numpy as np,trips,collections,sys
from r1m import w
def prep(G,A0,R,coins,sv,sl,S=(204,521)):
    """volume score, volatility score, readiness per trip x coin"""
    M=np.stack([G[c] for c in coins]);sp=(S[0],S[1],(S[0]*S[1])**.5)
    V=[];L=[];E=[]
    for r in R:
        e=(r['t']-A0)//60000
        f=lambda k,s:(M[:,k,e-len(w(s)):e]@w(s))
        V.append(f(1,sv));L.append(f(0,sl));low=np.minimum.reduce([f(2,s) for s in sp])
        E.append(M[:,2,e-1]/(low*1.0217)-1)
    return np.array(V),np.array(L),np.array(E)
def score(V,L,E,y,keep,wt,ready=None,ret=False):
    """select_forager_candidates, n_positions 1. ready: only coins whose readiness is below it"""
    p=np.full(V.shape[0],-1);V=np.nan_to_num(V,nan=-1)
    kth=-np.sort(-V,axis=1)[:,min(keep,V.shape[1])-1][:,None];m=(V>=kth)&np.isfinite(L)&np.isfinite(E)
    if ready is not None: m&=E<ready
    def n(x,hi):
        a=np.where(m,x,np.inf).min(1)[:,None];b=np.where(m,x,-np.inf).max(1)[:,None]
        d=np.where(b-a>0,b-a,1);return (x-a)/d if hi else (b-x)/d
    s=wt[0]*n(V,1)+wt[1]*n(E,0)+wt[2]*n(L,1);s=np.where(m,s,-np.inf)
    return s if ret else (s.argmax(1)==y)
if __name__=='__main__':
    A0=1794360000000;G=np.load('g15.npy',allow_pickle=True).item()
    al=trips.load();ent=sorted({r['coin'] for r in al if r['coin'] in G})
    R=[r for r in al if r['t']>A0+1500*60000];y=np.array([ent.index(r['coin']) for r in R]);print(len(R),len(ent))
    res=[]
    for sl in(60,90,120,180,240,300,420):
      V,L,E=prep(G,A0,R,ent,1440,sl)
      for keep in(8,10,12,14,16,18,20,24,30,40,len(ent)):
        for wt in[(0,0,1),(0,.1,.9),(0,.2,.8),(0,.3,.7),(0,.4,.6),(0,.5,.5),(.1,0,.9),(.2,0,.8),(.1,.1,.8),(.1,.3,.6)]:
          for rd in(None,0,.003):
            res.append((score(V,L,E,y,keep,wt,rd).mean().round(3),sl,keep,wt,rd))
    res.sort(key=lambda x:-x[0])
    for x in res[:12]:print(x)
    for q in range(4,5):
        for v in(None,0,.003):print('gate',v,max(x for x in res if x[4]==v)[:4])
    for v in sorted({x[3] for x in res}):print('weights',v,[max((x for x in res if x[3]==v and x[4]==g),key=lambda x:x[0]) for g in(None,.003)])
    for v in sorted({x[2] for x in res}):print('keep',v,max((x for x in res if x[2]==v and x[4] is None),key=lambda x:x[0]))
    for v in sorted({x[1] for x in res}):print('span',v,max((x for x in res if x[1]==v and x[4] is None),key=lambda x:x[0]))
