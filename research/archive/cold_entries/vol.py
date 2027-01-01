# grid spacing = base + .0871*r + b*EMA_span(ln(h/l) 1h); fit span on Jun 20-Aug, confirm Sep-Nov 1
from ladder import *
import os
H=3600000
def ema(x,s):
    a=2/(s+1);o=np.empty(len(x));n=d=0.
    for i,v in enumerate(x):n=n*(1-a)+a*v;d=d*(1-a)+a;o[i]=n/d
    return o
C={}
for fn in os.listdir('hl1h'):
    r=json.load(open('hl1h/'+fn))
    if r:C[fn[:-5]]=(r[0]['t'],np.array([[float(x[k]) for k in 'ohlcv'] for x in r]),np.array([x['t'] for x in r]))
for c,(a,x,t) in C.items():assert (np.diff(t)==H).all(),c
# initial cost of the current trip, by coin
ini={};P=[]
for o in seq:
    if o['side']=='B' and o['psize']<1e-9:ini[o['coin']]=0.
    if o['side']=='B' and o['ty'] in(0,1):ini[o['coin']]=ini.get(o['coin'],0)+o['cost']
    if o['ty']==4 and o['pp']>0 and o['coin'] in C and ini.get(o['coin']):
        r=.01059*o['psize']*o['pp']/ini[o['coin']]
        d=1-o['lim']/o['pp']; i=(o['t']//H*H-C[o['coin']][0])//H-1
        if i>=24*10 and r<1:P.append((o['t'],o['coin'],i,r,d,o['taker']))
if __name__=='__main__':
    SP=1788220800000 # 2026-09-01
    print('n',len(P),'fit',sum(p[0]<SP for p in P))
    d=np.array([p[4]-.0871*p[3] for p in P]);tr=np.array([p[0]<SP for p in P])
    res=[]
    for s in (3,6,12,18,24,30,36,48,60,72,96,120,168,240,336,500,672,1000,1500,2490):
        E={c:ema(np.log(C[c][1][:,1]/C[c][1][:,2]),s) for c in C}
        L=np.array([E[p[1]][p[2]] for p in P]);X=np.c_[np.ones(len(L)),L]
        b=np.linalg.lstsq(X[tr],d[tr],rcond=None)[0]
        for _ in range(20): # robust
            w=1/np.maximum(abs(d-X@b),1e-5)**.5;b=np.linalg.lstsq(X[tr]*w[tr,None],d[tr]*w[tr],rcond=None)[0]
        e=abs(d-X@b)*1e4;res.append((np.median(e[tr]),s,b.round(4),np.median(e[~tr]),np.percentile(e[~tr],[75,90]).round(1)))
    for x in res:print('span',x[1],'base,b',x[2],'fit med err bps',round(x[0],2),'confirm',round(x[3],2),x[4])
