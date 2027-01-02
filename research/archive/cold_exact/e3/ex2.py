import numpy as np,trips
from picks import P
from r1m import D,ema,w
ent=sorted({r['coin'] for r in trips.load() if r['coin'] in D})
lo=max(v[0] for v in D.values() if len(v[1])>4900)
Q=[p for p in P if p['t']>lo+420*60000 and p['t']<min(v[0]+len(v[1])*60000 for v in D.values() if len(v[1])>4900)]
T0=lo//60000
if __name__=='__main__':
    print(len(P),len(Q),[ (q['coin'],trips.T(q['t'])) for q in Q if q['t']>1798761600000])
    y=np.array([ent.index(q['coin']) for q in Q]);n=len(Q)
    def M(k,s,lag):return np.array([[ema(c,k,q['t']-lag*60000,s) for c in ent] for q in Q])
    import fit2
    out=[]
    for lag in(0,1,2):
        V=M(2,520,lag);low=np.minimum.reduce([M(3,s,0) for s in(204,521,(204*521)**.5)])
        px=np.array([[D[c][3][int(q['t']//60000-D[c][0]//60000-1)] for c in ent] for q in Q]);E=px/(low*1.0217)-1
        for sl in range(30,421,2):
            L=M(1,sl,lag)
            for we in(0,.05,.1,.15,.2,.25,.3,.35,.4,.5):
                for keep in(20,24):
                    h=fit2.score(V,L,E,y,keep,(0,we,1-we));out.append((h.sum(),sl,we,lag,keep,''.join('x' if a else '.' for a in h)))
    out.sort(key=lambda o:-o[0])
    print(' '.join(q['coin'] for q in Q))
    for o in out[:15]:print(*o)
    for lag in(0,1,2):
        for we in(0,.1,.15,.2,.25,.3,.4):
            b=[o for o in out if o[3]==lag and o[2]==we];m=b[0][0];print('lag',lag,'we',we,'best',m,'of',n,'spans',sorted({o[1] for o in b if o[0]==m})[:30])
