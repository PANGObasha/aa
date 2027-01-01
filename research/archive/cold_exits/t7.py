from state import *; import numpy as np
O,h,_,_=build()
c=[o for o in O if o['ty']==7 and o['maker'] and o['we']<.76]
E=[o for o in c if o['t']<1782864000000];L=[o for o in c if o['t']>=1782864000000]  # split 1 July
def fit(z):
    x=np.array([o['we'] for o in z]);y=np.array([100*(o['px']/o['avg']-1) for o in z]);k=np.ones(len(x),bool)
    for _ in range(8): a,b=np.polyfit(x[k],y[k],1);k=abs(y-a*x-b)<.02
    return a,b
a,b=fit(E);print("TP fit Feb-Jun",a,b,"Jul-Oct",fit(L))
e=np.array([100*(o['px']/o['avg']-1)-a*o['we']-b for o in L]);print("holdout err pct pts",np.percentile(e,[5,25,50,75,95]).round(3),"within .03:",(abs(e)<.03).mean(),"n",len(L),"baseline fixed 1.34 within .03:",np.mean([abs(100*(o['px']/o['avg']-1)-1.34)<.03 for o in L]))
# TP moves with time? err vs hours since last fill of trip (buys)
lastbuy={};res=[]
for o in sorted(O,key=lambda o:o['t']):
    if o['side']=='B': lastbuy[o['coin']]=o['t2']
    elif o in c and o['coin'] in lastbuy: res.append(((o['t']-lastbuy[o['coin']])/3.6e6,100*(o['px']/o['avg']-1)-a*o['we']-b))
res=np.array(res)
for lo,hi in((0,.25),(.25,1),(1,4),(4,12),(12,200)):
    z=res[(res[:,0]>=lo)&(res[:,0]<hi),1];print("hours since last add",lo,hi,len(z),"median err",np.median(z).round(4))
print("UNSTUCK allowance")
cum=0;peak=0;S=sorted([f for f in fills],key=lambda f:f['time'])
pn=[(f['time'],float(f['closedPnl'])) for f in S]; pg=[(f['time'],float(f['closedPnl'])-float(f['fee'])) for f in S]
for o in O:
    if o['ty']==9:
        for nm,P,lb in(("30d",pn,30),("all",pn,999),("30dnet",pg,30)):
            z=np.cumsum([p for t,p in P if o['t']-lb*864e5<t<o['t']]);m=max(z.max(),0);dr=m-z[-1];pk=o['bal']+dr
            print(d(o['t']),o['coin'],nm,f"cut@px {o['n']/o['bal']:.3f} dropSincePeak {dr/pk:.4f} loss {-o['pnl']/pk:.4f} used after {(dr-o['pnl'])/pk:.4f}",end=' | ')
        print()
# ladder
oo=sorted([x for x in raw("open_orders") if x['side']=='B'],key=lambda x:-float(x['limitPx']))
q=21.884;av=154.304;bal=279946.8
print("ladder:")
for x in oo:
    p=float(x['limitPx']);s=float(x['sz']);print(f"we {q*av/bal:.4f} dist {100*(1-p/av):.3f}% ratio {s/q:.3f}");av=(av*q+p*s)/(q+s);q+=s
print("final we",q*av/bal)
