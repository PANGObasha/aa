"""Intervals for L*(close_trailing_qty_pct), L*(1+ratio), L*unstuck_close_pct from each order; balance offset estimated from portfolio snapshots."""
from st import *
import glob
p=dict(json.load(open(glob.glob('port_*')[0])))
av=sorted({(t,float(a)) for k in ('allTime','month','week','day') for t,a in p[k]['accountValueHistory']})
Ts=[h[0] for h in H]
# offset where exposure small
import collections
posat=[];cur={}
off=[]
ev2=sorted([(o['t2'],o) for o in O],key=lambda x:x[0]); 
st_=[];c={}
for t,o in ev2:
    c[o['coin']]=(o['pos']+(o['q'] if o['side']=='B' else -o['q']))*o['avg'] if o['side']=='A' else o['pos']*o['avg']+o['n']
    st_.append((t,sum(c.values())))
tt=[x[0] for x in st_]
for t,a in av:
    i=bisect.bisect(Ts,t)-1;j=bisect.bisect(tt,t)-1
    if j>=0 and st_[j][1]/H[i][1]<.03: off.append((t,a-H[i][1]))
if __name__=='__main__':
    print([(T(t)[:8],round(a,1)) for t,a in off])
def offset(t):
    n=sorted(off,key=lambda x:abs(x[0]-t))[:3]; return sorted(x[1] for x in n)[1]
if __name__=='__main__':
    for o in O:
        b=o['bal']+offset(o['t']); d=10.0**-META[o['coin']]['szDecimals']; d6=10.0**(6-META[o['coin']]['szDecimals'])
        A=int(o['avg']*d6+1e-6)/d6
        if o['ty']=='0008':
            full=o['q']*A/b
            if o['we']>1.2: print(T(o['t'])[:14],o['coin'],'L*pct in (%.5f,%.5f)'%((o['q']-d)*A/b,full),'q/pos %.5f'%(o['q']/o['pos']),'we %.5f'%(o['pos']*A/b))
            else: print(T(o['t'])[:14],o['coin'],'L*(1+r) %.5f +- %.5f'%((o['pos']-o['q']/1.01)*A/b,d/2*A/b),'bal',round(b))
        if o['ty']=='0009': print(T(o['t'])[:14],o['coin'],'UNSTUCK q*ask/bal: at last fill px %.5f first %.5f'%(o['q']*o['lastpx']/b,o['q']*o['px0']/b),'lot %.5f'%(d*o['px0']/b),'taker',o['taker'])
