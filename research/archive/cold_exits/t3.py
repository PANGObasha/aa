from state import *; import numpy as np
O,h,_,_=build(); M=lambda o:d(o['t'])[:2]
q=lambda a:"n=%4d  "%len(a)+" ".join(f"{x:8.4f}" for x in np.percentile(a,[5,25,50,75,95])) if len(a) else "-"
ms=sorted({M(o) for o in O})
print("INITIAL n/bal (fully filled unknown)")
for m in ms: print(m,q([o['n']/o['bal'] for o in O if o['ty']==0 and M(o)==m]))
print("REENTRY 0x4 qty/pos")
for m in ms: print(m,q([o['q']/o['pos'] for o in O if o['ty']==4 and M(o)==m and o['pos']>0]))
print("REENTRY px/avg-1 %")
for m in ms: print(m,q([100*(o['px']/o['avg']-1) for o in O if o['ty']==4 and M(o)==m and o['pos']>0]))
print("CLOSE 7 px/avg-1 %")
for m in ms: print(m,q([100*(o['px']/o['avg']-1) for o in O if o['ty']==7 and M(o)==m and o['pos']>0]))
print("CLOSE 7 share")
for m in ms: print(m,q([o['q']/o['pos'] for o in O if o['ty']==7 and M(o)==m and o['pos']>0]))
print("unstuck")
for o in O:
    if o['ty'] in(9,8): print(o['ty'],d(o['t']),d(o['t2']),o['coin'],f"WE {o['we']:.3f} cut {o['q']*o['avg']/o['bal']:.3f} of bal; px {o['px']/o['avg']-1:+.2%} loss/bal {o['pnl']/o['bal']:+.2%} bal {o['bal']:.0f}", o['maker'])
print("cropped/inflated: WE before -> after")
for o in O:
    if o['ty'] in(3,5,6): print(o['ty'],d(o['t']),o['coin'],f"{o['we']:.3f} -> {(o['pos']*o['avg']+o['n'])/o['bal']:.3f} q/pos {o['q']/max(o['pos'],1e-9):.2f} dist {o['px']/o['avg']-1 if o['avg'] else 0:+.2%}")
