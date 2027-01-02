from trail import *
import numpy as np
r={}
for o in O.values():
    if o['ty']!='0000' or o['s0']>0: continue
    b=raw(o['t']-1);h=step(o['c'])/2
    if h/o['q']>.004: continue
    k=time.strftime('%y-%m-%d',time.gmtime(o['t']/1e3));r.setdefault(k[:7],[]).append(o['n']/b)
for k,v in r.items(): print(k,len(v),'med %.6f p10 %.6f p90 %.6f'%(np.median(v),np.percentile(v,10),np.percentile(v,90)),[round(x,6) for x in v[:6]])
