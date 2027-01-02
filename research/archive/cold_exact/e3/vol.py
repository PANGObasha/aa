import numpy as np,trips,fit2
A0=1794360000000;G=np.load('g15.npy',allow_pickle=True).item()
al=trips.load();ent=sorted({r['coin'] for r in al if r['coin'] in G})
R=[r for r in al if r['t']>A0+1500*60000];y=np.array([ent.index(r['coin']) for r in R]);j=np.arange(len(R))
print('HL volume rank of the coin he bought, among the %d coins he ever bought'%len(ent))
for sv in(60,120,240,360,520,720,1000,1440):
    V,L,E=fit2.prep(G,A0,R,ent,sv,150);rk=(V>V[j,y][:,None]).sum(1)+1;s=np.sort(rk)[::-1]
    # higher-volatility, ready coins that were skipped although they rank above k by volume -> upper bound on keep
    up=(L>1.3*L[j,y][:,None])&(E<.002);r2=(-V).argsort(1).argsort(1)+1
    print(sv,'largest ranks',s[:12],'share<=12 %.2f <=16 %.2f <=20 %.2f <=24 %.2f'%tuple((rk<=k).mean() for k in(12,16,20,24)),'| skipped clear leaders (>1.3x, ready) at volume rank:',sorted(r2[up])[:40])
V,L,E=fit2.prep(G,A0,R,ent,520,150)
rk=(V>V[j,y][:,None]).sum(1)+1
for i in np.argsort(-rk)[:12]:print(R[i]['coin'],trips.T(R[i]['t']),rk[i],'maker/taker',R[i]['taker'])
ok=fit2.score(V,L,E,y,24,(0,0,1));ok2=fit2.score(V,L,E,y,24,(.05,.15,.8))
t=np.array([r['t'] for r in R])
for a,b,n in((0,1797379200000,'15m candles 12 Nov-15 Dec'),(1797379200000,1798590000000,'5m candles 16-30 Dec'),(1798590000000,9e15,'1m')):
    g=(t>=a)&(t<b);print(n,g.sum(),'vol only %.2f'%ok[g].mean(),'weights %.2f'%ok2[g].mean())
