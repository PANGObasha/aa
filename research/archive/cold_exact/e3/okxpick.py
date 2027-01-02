# same rule, Hyperliquid inputs against OKX inputs (1m candles), at each of his trip starts and hourly
import numpy as np,trips,fit2,ok,json
A0=1794360000000;G=np.load('g15.npy',allow_pickle=True).item()
d=json.load(open('../../inst.json'));d=d['data'] if isinstance(d,dict) else d
ct={x['instId'][:-10]:float(x['ctVal'])*float(x['ctMult'] or 1) for x in d if x['instId'].endswith('-USDT-SWAP')}
al=trips.load();ent=sorted({r['coin'] for r in al if r['coin'] in G});O={}
N=next(iter(G.values())).shape[1]
for c in ent:
    a=ok.load(c)
    if a is None: continue
    m=np.full((3,N),np.nan);i=((a[:,0]-A0)//60000).astype(int);g=(i>=0)&(i<N);i=i[g];a=a[g]
    m[0,i]=np.log(a[:,2]/a[:,3]);m[2,i]=a[:,4]
    p='/home/user/aa/research/data/okx/'+ok.okname(c)+'.json'
    if a.shape[1]>5: m[1,i]=a[:,5]*ct[ok.okname(c)]*a[:,4]
    else: print('no volume',c);continue
    O[c]=m
C=sorted(O);end=1798761600000
print(len(C),'coins with OKX 1m candles; missing:',[c for c in ent if c not in O])
H={c:G[c] for c in C};Mix={c:np.stack([G[c][0],O[c][1],G[c][2]]) for c in C}
T1=[r for r in al if A0+1500*60000<r['t']<end];T2=[dict(t=t) for t in range(A0+1500*60000,end,3600000)]
for name,T in(('his trip starts',T1),('every hour',T2)):
  for sl in(120,180):
    for keep in(8,12,14,20,len(C)):
        for w in((0,0,1),(.1,.15,.75)):
            p=[fit2.score(*fit2.prep(X,A0,T,C,520,sl),None,keep,w,ret=True).argmax(1) for X in(H,Mix,O)]
            ex=''
            if name[0]=='h':
                y=np.array([C.index(r['coin']) if r['coin'] in C else -1 for r in T]);g=y>=0
                ex='his coin: HL %.2f, OKX volume %.2f, all OKX %.2f (n %d)'%(*[(q==y)[g].mean() for q in p],g.sum())
            print(name,len(T),'span',sl,'keep',keep,w,'| pick changes: OKX volume only %.0f%%, OKX volume and candles %.0f%%'%(100*(p[0]!=p[1]).mean(),100*(p[0]!=p[2]).mean()),ex)
import collections
V,L,E=fit2.prep(O,A0,T2,C,520,150);p=fit2.score(V,L,E,None,14,(0,0,1),ret=True).argmax(1)
print('OKX picks',collections.Counter(C[i] for i in p).most_common(12))
V,L,E=fit2.prep(H,A0,T2,C,520,150);p=fit2.score(V,L,E,None,14,(0,0,1),ret=True).argmax(1)
print('HL picks',collections.Counter(C[i] for i in p).most_common(12))
