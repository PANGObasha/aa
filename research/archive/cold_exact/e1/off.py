from trail import *
import numpy as np
r=[]
for o in O.values():
    if o['ty']!='0000' or o['s0']>0: continue
    b=raw(o['t']-1)-off0;e=o['n']/.01206575-b;h=step(o['c'])/2*o['pmax']/.0120657
    r.append((o['t'],e,h,b))
for lim in range(0,len(r),25):
    v=[x for x in r[lim:lim+25] if x[2]<max(3,.0004*x[3])]
    if v: m=np.median([x[1] for x in v]);print(ts(v[0][0]),len(v),'B~%.0f'%np.median([x[3] for x in v]),'offset med %.1f max %.1f'%(m,max(x[1] for x in v)), 'lot err %.1f'%np.median([x[2] for x in v]))
