# spacing law on OKX 15m -> 1h candles from 15 January; fit to Jun 30, confirm Jul-Nov 1
from gate2 import *
from vol import ema
H=3600000;SP=1782864000000
HR={}
for c,a in K.items():
    g=(a[:,0]//H).astype(int);u,st=np.unique(g,return_index=True)
    HR[c]=(u,np.log(np.maximum.reduceat(a[:,2],st)/np.minimum.reduceat(a[:,3],st)))
ini={};P=[]
for o in seq:
    c=o['coin']
    if o['side']=='B' and o['psize']<1e-9:ini[c]=0.
    if o['side']=='B' and o['ty'] in(0,1):ini[c]=ini.get(c,0)+o['cost']
    if o['ty']==4 and o['pp']>0 and c in HR and ini.get(c):
        r=.01059*o['psize']*o['pp']/ini[c];i=int(o['t']//H-HR[c][0][0])-1
        if i>=24*12 and r<1:P.append((o['t'],c,i,r,1-o['lim']/o['pp']))
if __name__=='__main__':
    d=np.array([p[4]-.0871*p[3] for p in P]);tr=np.array([p[0]<SP for p in P]);print('n',len(P),'fit',tr.sum());best=None
    for s in (24,72,168,240,288,336,384,432,500,600,672,800,1000,1500,2500):
        E={c:ema(HR[c][1],s) for c in HR};Lr=np.array([E[p[1]][p[2]] for p in P]);X=np.c_[np.ones(len(Lr)),Lr];b=np.linalg.lstsq(X[tr],d[tr],rcond=None)[0]
        for _ in range(30):
            w=1/np.maximum(abs(d-X@b),1e-5)**.5;b=np.linalg.lstsq(X[tr]*w[tr,None],d[tr]*w[tr],rcond=None)[0]
        e=abs(d-X@b)*1e4;print(s,b.round(4),'fit med',np.median(e[tr]).round(1),'confirm med/75/90',np.percentile(e[~tr],[50,75,90]).round(1))
    e=abs(d-np.median(d[tr]))*1e4;print('fixed % baseline: fit',np.median(e[tr]).round(1),'confirm',np.percentile(e[~tr],[50,75,90]).round(1),'const',np.median(d[tr]))
