import numpy as np,itertools,trips,collections
from r1m import D,ema
S0,S1,DIST=204.,521.,-0.0217
allR=trips.load();ent=sorted({r['coin'] for r in allR if r['coin'] in D})
lo=max(v[0] for v in D.values() if len(v[1])>4900)
R=[r for r in allR if r['t']>lo+540*60000]
def norm(x,hi):
    a,b=x.min(),x.max()
    if b-a<=2.2e-16:return np.ones(len(x))
    return (x-a)/(b-a) if hi else (b-x)/(b-a)
def feats(t,coins,svol,slr):
    v=np.array([ema(c,2,t,svol) for c in coins]);l=np.array([ema(c,1,t,slr) for c in coins])
    low=np.array([min(ema(c,3,t,s) for s in(S0,S1,(S0*S1)**.5)) for c in coins])
    px=np.array([D[c][3][min(len(D[c][3])-1,t//60000-D[c][0]//60000-1)] for c in coins])
    return v,l,px/(low*(1-DIST))-1
def pick(f,keep,w):
    v,l,e=f;k=np.argsort(-v,kind='stable')[:keep]
    s=w[0]*norm(v[k],1)+w[1]*norm(e[k],0)+w[2]*norm(l[k],1)
    o=np.argsort(-s,kind='stable');return k[o],s[o]
if __name__=='__main__':
    print(len(ent),len(R))
    res=[]
    for sv in(500,1000,1440):
      for sl in(60,120,180,240,360):
        F=[feats(r['t'],ent,sv,sl) for r in R]
        for keep in(8,10,12,14,16,18,20,25,30,40,len(ent)):
          for w in[(0,0,1),(0,1,0),(0,.2,.8),(0,.4,.6),(0,.6,.4),(0,.8,.2),(.1,0,.9),(.2,0,.8),(.3,0,.7),(.2,.3,.5),(.1,.5,.4)]:
            h=[ent[pick(f,keep,w)[0][0]]==r['coin'] for f,r in zip(F,R)]
            res.append((sum(h),sv,sl,keep,w))
    res.sort(key=lambda x:-x[0])
    for x in res[:25]:print(x)
    print(collections.Counter(x[0] for x in res))
    b=collections.defaultdict(int)
    for x in res:b[x[4]]=max(b[x[4]],x[0])
    print(dict(b))
    for r in R:
        f=feats(r['t'],ent,1000,180);k=ent.index(r['coin']);o=np.argsort(-f[1])
        print(r['coin'],trips.T(r['t']),'taker',r['taker'],'vrank',int((f[0]>f[0][k]).sum())+1,'| vol-rank,log range bps,readiness%:',' '.join(f"{ent[i]}({int((f[0]>f[0][i]).sum())+1},{f[1][i]*1e4:.1f},{f[2][i]*100:.1f})" for i in o[:9]),'| own',f"{f[1][k]*1e4:.1f},{f[2][k]*100:.1f}")
