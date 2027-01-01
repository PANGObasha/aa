from state import *; import numpy as np
O,h,_,_=build(); tr=[];cur={}
for o in O:
    c=o['coin']
    if o['side']=='B':
        if o['pos']==0 or c not in cur: cur[c]=dict(c=c,t=o['t'],bal=o['bal'],adds=0,we=0,pnl=0,ty=[],n0=o['n'])
        elif o['ty'] in(3,4,5,6): cur[c]['adds']+=1
        t=cur[c];t['we']=max(t['we'],(o['pos']*o['avg']+o['n'])/o['bal'])
    elif c in cur:
        t=cur[c];t['pnl']+=o['pnl']/o['bal'];t['ty'].append(o['ty']);t['usd']=t.get('usd',0)+o['pnl']
        if o['q']>=o['pos']*(1-1e-6): t['t2']=o['t2'];tr.append(cur.pop(c))
print(len(tr),"wins",np.mean([t['pnl']>0 for t in tr]),"sum pnl/bal",sum(t['pnl'] for t in tr))
b=[(0,0),(1,1),(2,2),(3,3),(4,4),(5,5),(6,99)]
for lo,hi in b:
    z=[t for t in tr if lo<=t['adds']<=hi]
    if z: print("adds",lo,"n",len(z),"win %.2f"%np.mean([t['pnl']>0 for t in z]),"sum/bal %+.3f"%sum(t['pnl'] for t in z),"worst %+.3f"%min(t['pnl'] for t in z),"med hold h %.1f max %.0f"%(np.median([(t['t2']-t['t'])/36e5 for t in z]),max((t['t2']-t['t'])/36e5 for t in z)))
print("worst / full");
for t in sorted(tr,key=lambda t:t['pnl'])[:10]+[t for t in tr if t['we']>1]: print(d(t['t']),d(t['t2']),t['c'],"adds",t['adds'],"we %.2f"%t['we'],"pnl/bal %+.2%%".replace('%%','%')%t['pnl'] if 0 else f"pnl/bal {t['pnl']:+.2%} usd {t['usd']:.0f} exits {[x for x in t['ty']]}"[:160])
# still-holding gaps: sizes of first order exact
z=[t['n0']/t['bal'] for t in tr];print("first/bal within 1% of .01208:",np.mean([abs(x/.01208-1)<.012 for x in z]))
m={}
for t in tr: m.setdefault(d(t['t2'])[:2],[]).append(t)
for k,v in m.items(): print(k,len(v),f"{sum(x['pnl'] for x in v):+.3f} without full trips {sum(x['pnl'] for x in v if x['we']<1):+.3f}")
