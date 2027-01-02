from bal import *
from vol5 import prep,iv
import numpy as np
P=prep('dec');O={}
for x in json.load(open(D+'orders.json'))+json.load(open(H+'hist.json')):
    r=x['order']
    if (r.get('cloid') or '______')[2:6]=='0000': O[r['oid']]=(r['timestamp'],r['coin'],float(r['limitPx']),float(r['origSz']))
OO=sorted(O.values());lo,hi=0,9;n=ok=0
wl,wh=[],[]
for x,vs in P:
    if len(vs)!=1 or len(x['os'])<6: continue
    c=[o for o in OO if o[1]==x['c'] and 0<x['t']-o[0]<400e3]
    if not c: continue
    o=c[-1];_,_,L=iv(x,.0871,vs[0]);dB=raw(x['t'])-raw(o[0]-1);B=raw(x['t'])
    Lb=L*(1-dB/B)  # L at initial-order balance
    h=step(o[1])/2;dL=x['dL']+x['tk']*0
    a=(o[3]-h)*o[2]/(Lb+x['dL']);b=(o[3]+h)*o[2]/(Lb-x['dL']);n+=1;wl.append(a);wh.append(b);print(ts(o[0]),o[1],'%.8f %.8f'%(a,b))
print('iqp*W/W_grid: max lo %.8f min hi %.8f'%(max(wl),min(wh)),n)
# target for round values
for W,r in((1.248,-.0958),(1.248,-.09583),(1.248,-.09585),(1.248,-.0959)):
    print(W,r,'W_grid',W*(1+r)*1.01,'iqp range',max(wl)*W*(1+r)*1.01/W,min(wh)*(1+r)*1.01)
