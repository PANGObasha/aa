from state import *; import numpy as np
from collections import Counter,defaultdict
O,h,pos,avg=build()
# time-weighted n positions / gross
ev=[]; p=defaultdict(float);a=defaultdict(float)
import bisect; T=[x for x,_ in h];B=[y for _,y in h]
tl=[]
for f in fills:
    c=f['coin'];s=float(f['sz']);x=float(f['px'])
    if f['side']=='B': a[c]=(a[c]*p[c]+s*x)/(p[c]+s);p[c]+=s
    else:
        p[c]-=s
        if p[c]<1e-9:p.pop(c);a.pop(c)
    bal=B[bisect.bisect(T,f['time'])-1]
    w={k:p[k]*a[k]/bal for k in p if p[k]>0}
    tl.append((f['time'],len(w),sum(w.values()),max(w.values(),default=0),dict(w),bal))
dt=np.diff([x[0] for x in tl]+[CUT])
n=np.array([x[1] for x in tl]);g=np.array([x[2] for x in tl]);m=np.array([x[3] for x in tl])
for k in range(n.max()+1): print("n open",k,f"{dt[n==k].sum()/dt.sum():.3%}")
mon=np.array([d(x[0])[:2] for x in tl])
for k in sorted(set(mon)): print(k,{i:round(float(dt[(n==i)&(mon==k)].sum()/dt[mon==k].sum()),3) for i in range(1,n.max()+1)},"max gross %.3f"%g[mon==k].max())
o=np.argsort(g);cw=np.cumsum(dt[o])/dt.sum()
print("gross pct time",[(q,round(float(g[o][np.searchsorted(cw,q)]),3)) for q in(.5,.75,.9,.95,.99)],g.max())
seen=None
for x in sorted(tl,key=lambda x:-x[2])[:400]:
    if (d(x[0])[:5])!=seen: seen=d(x[0])[:5]; print(d(x[0]),x[1],round(x[2],3),{k:round(v,3) for k,v in x[4].items()})
# initial rules when other open
print("initial when npos>0", Counter(o['npos'] for o in O if o['ty']==0 and o['pos']==0))
trip_max=defaultdict(float)
