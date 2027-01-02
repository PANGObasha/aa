# how well does the OKX 1m log range reproduce the Hyperliquid one, minute by minute window
import numpy as np,ok,trips
from r1m import D,ema,W,w
rows=[]
for c in sorted({r['coin'] for r in trips.load()}):
    a=ok.load(c)
    if a is None or c not in D: continue
    t=np.arange(D[c][0]+600*60000,1798761600000,15*60000)
    x=dict(zip(a[:,0].astype(int),np.log(a[:,2]/a[:,3])))
    y=w(180);r=[]
    for s in t:
        k=[x.get(int(s-60000*(180-i))) for i in range(180)]
        if None in k: continue
        r.append((y@np.array(k),ema(c,1,s,180)))
    if len(r)>20:
        r=np.array(r);q=np.log(r[:,1]/r[:,0]);rows.append((c,len(r),np.exp(np.median(q)),q.std()))
for r in rows:print('%s %d HL/OKX %.3f sd %.3f'%r)
