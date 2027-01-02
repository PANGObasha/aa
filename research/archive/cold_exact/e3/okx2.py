# final rule (span 119, volatility only) on OKX inputs against Hyperliquid inputs, 30-31 Dec exact 1m on both sides, and since 12 Nov
import numpy as np,fit2,trips,ok
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import okxpick as o
G2=np.load('g2.npy',allow_pickle=True).item();C=o.C;A0=o.A0
def chg(T,H,X,keep):
    p=[fit2.score(*fit2.prep(Y,A0,T,C,520,119),None,keep,(0,0,1),ret=True).argmax(1) for Y in(H,X)];return (p[0]!=p[1]).mean(),p
H={c:G2[c] for c in C};Mix={c:np.stack([G2[c][0],o.O[c][1],G2[c][2]]) for c in C}
X1=[dict(t=t) for t in range(1798591500000+125*60000,1798761600000,300000)]
for n,T in(('exact, 30 Dec 02:50 - 31 Dec, every 5 min',X1),('12 Nov - 31 Dec, hourly',o.T2)):
    for k in(12,17,24,len(C)):
        r=[chg(T,H,Y,k)[0] for Y in(Mix,o.O)];print(n,len(T),'keep',k,'of',len(C),'| OKX volume only %.0f%% | OKX volume and OKX candles %.0f%%'%(100*r[0],100*r[1]))
