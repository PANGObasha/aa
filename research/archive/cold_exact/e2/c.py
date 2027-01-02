"""Grid closes: fit start/slope from exact price rounding. Price tick on HL: 5 sig figs and max 6-szDecimals decimals."""
from st import *
import numpy as np, math, collections
g=[o for o in O if o['ty']=='0007' and not o['taker']]
r=[]
for o in g:
    r.append((o['t'],o['we'],o['px0']/o['avg']-1,o['q']/o['pos'],o['coin'],o['px0'],o['avg'],o['bal'],o['pos'],o['q']))
by=collections.defaultdict(list)
for x in r: by[T(x[0])[:5][:2]].append(x)
for m,v in sorted(by.items()):
    v=[x for x in v if x[1]<0.75]
    a=np.array([(x[1],x[2]) for x in v]); A=np.c_[np.ones(len(a)),a[:,0]]
    c=np.linalg.lstsq(A,a[:,1],rcond=None)[0]; 
    for _ in range(6):
        e=abs(a[:,1]-A@c);k=e<3*np.median(e)+1e-7;c=np.linalg.lstsq(A[k],a[k,1],rcond=None)[0]
    print(m,len(v),'start %.6f slope %.6f'%tuple(c),'med err',np.median(abs(a[:,1]-A@c)),'share q/pos',np.round(np.quantile([x[3] for x in v],[.05,.25,.5]),3))
