from state import *; import numpy as np
O,h,_,_=build()
r=[o for o in O if o['ty']==4 and o['pos']>0]
print("spacing by WE-bucket (%)")
for lo,hi in((0,.02),(.02,.05),(.05,.1),(.1,.2),(.2,.5),(.5,.9)):
    a=[100*(1-o['px']/o['avg']) for o in r if lo<=o['we']<hi]; print(lo,hi,len(a),np.percentile(a,[5,25,50,75,95]).round(2) if a else '')
c=[o for o in O if o['ty']==7]
print("TP by WE-bucket")
for lo,hi in((0,.015),(.015,.05),(.05,.1),(.1,.2),(.2,.5),(.5,1.3)):
    a=[100*(o['px']/o['avg']-1) for o in c if lo<=o['we']<hi]; print(lo,hi,len(a),np.percentile(a,[5,25,50,75,95]).round(3) if a else '')
print("type7 closes with we>.5 or share<.99")
for o in c:
    if o['we']>.5 or o['q']/o['pos']<.99 and o['we']>.1: print(d(o['t']),o['coin'],f"we {o['we']:.3f} px {o['px']/o['avg']-1:+.2%} share {o['q']/o['pos']:.3f} cut {o['q']*o['avg']/o['bal']:.3f}",o['maker'])
# per-loss/ trips
