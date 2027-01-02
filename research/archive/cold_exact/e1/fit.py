from lad import *
import numpy as np
def rnd(x,s): return round(round(x/s)*s,10)
def dn(x,s): return round(math.floor(x/s+1e-9)*s,10)
# merge ladders: full rung set from position
R=[]
for x in g:
    os=sorted(x['o'],key=lambda r:-r['px']); c,s,a=x['k']
    if s==0: continue
    R.append((x['t0'],c,s,a,os))
# 1. DDF from consecutive rungs, chain psize exactly (only ladders starting at next rung)
lo,hi=0,9;bad=[];n=0
for t,c,s,a,os in R:
    st=step(c);ps=s
    chain=[]
    for r in os:
        if r['ty']!='0004':break
        l=(r['q']-st/2)/ps;h=(r['q']+st/2)/ps
        if not 1.3<r['q']/ps<1.36: break
        chain.append((l,h));ps=round(ps+r['q'],8)
    for l,h in chain:
        n+=1
        if 1.33<l-1e-9 or 1.33>h+1e-9: bad.append((ts(t),c,l,h))
        else: lo=max(lo,l);hi=min(hi,h)
print('DDF interval',lo,hi,'tested',n,'bad',len(bad),bad[:20])
