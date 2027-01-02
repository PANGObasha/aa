import numpy as np,trips
from r1m import D,ema
from fit1 import ent,R,norm
S=list(range(10,541,5))
def sets(t,coins,y,dt=0):
    L=np.array([[ema(c,1,t-dt*60000,s) for c in coins] for s in S]);return L
for r in R:
    v=np.array([ema(c,2,r['t'],520) for c in ent]);top=[ent[i] for i in np.argsort(-v)[:30]]
    if r['coin'] not in top: print(r['coin'],'vrank',int((v>v[ent.index(r['coin'])]).sum())+1);top.append(r['coin'])
    L=sets(r['t'],top,None);y=top.index(r['coin']);w=L.argmax(1);ok=[s for s,a in zip(S,w) if a==y]
    # smallest relative gap to the leader
    g=(L.max(1)/L[:,y]-1);j=g.argmin()
    def rng(o):
        if not o:return '-'
        out=[];a=p=o[0]
        for x in o[1:]+[9**9]:
            if x!=p+5: out.append(f'{a}-{p}');a=x
            p=x
        return ' '.join(out)
    print(r['coin'],trips.T(r['t']),'taker' if r['taker'] else 'maker','spans where first:',rng(ok),'| gap at 60/90/120/150/180/240/360:',' '.join(f"{g[S.index(s)]*100:.0f}%{top[w[S.index(s)]]}" for s in(60,90,120,150,180,240,360)))
