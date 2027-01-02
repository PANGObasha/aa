# Hyperliquid 1m log range before 30 Dec: OKX 1m shape, rescaled to the level modelled from HL 5m/15m candles
import numpy as np,ok
A0=1794360000000;G=np.load('g15.npy',allow_pickle=True).item();N=next(iter(G.values())).shape[1];CUT=(1798591500000-A0)//60000
nok=[]
for c in G:
    a=ok.load(c)
    if a is None:nok.append(c);continue
    x=np.full(N,np.nan);i=((a[:,0]-A0)//60000).astype(int);g=(i>=0)&(i<N);x[i[g]]=np.log(a[g,2]/a[g,3])
    cl=np.full(N,np.nan);cl[i[g]]=a[g,4]
    k=np.ones(15)   # level over 15 minutes
    for s in range(0,CUT-14,15):
        o=x[s:s+15];h=G[c][0,s:s+15]
        if np.isfinite(o).all() and o.sum()>0 and np.isfinite(h).all():G[c][0,s:s+15]=o*h.sum()/o.sum()
        q=cl[s:s+15];z=G[c][2,s:s+15]
        if np.isfinite(q).all() and np.isfinite(z).all():G[c][2,s:s+15]=q*z.mean()/q.mean()
np.save('g2.npy',G,allow_pickle=True);print('no OKX shape:',nok)
