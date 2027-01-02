from st import *
import numpy as np,collections,glob
from ex import close_px
from c2 import tick
W=[x for x in led if x['delta']['type']=='vaultWithdraw']
wt=sorted(x['time'] for x in W)
print('withdrawals',len(W)); un=[]; n=0;net=[0,0]
for o in O:
    if o['side']=='A' and o['ty']=='':
        n+=1; d=min(abs(o['t']-t) for t in wt)
        if d<3000: net[0]+=o['pnl']
        else: un.append((o,d)); net[1]+=o['pnl']
print('untagged sells',n,'within 3s of a withdrawal',n-len(un),'pnl',[round(x) for x in net])
for o,d in un: print('  ',T(o['t']),o['oid'],o['coin'],'pos',round(o['pos'],3),'sold',round(o['q'],3),'share %.3f'%(o['q']/o['pos']),'px %.6g'%o['px'],'vs avg %+.2f%%'%(100*(o['px']/o['avg']-1)),'pnl %.0f'%o['pnl'],'we %.3f'%o['we'],'taker',o['taker'],'nearest withdrawal %.0fs'%(d/1000),'fills',o['fills'])
# liquidation / settlement flags
print(collections.Counter(f['dir'] for f in fills)); print([ (T(f['time']),f['coin'],f['dir']) for f in fills if f.get('liquidation')][:5])
# monthly exposure and holding time
trip=[];open_={}
mx=collections.defaultdict(float); E_=[]
for o in O:
    c=o['coin']; w2=((o['pos']*o['avg']+o['n']) if o['side']=='B' else (o['pos']-o['q'])*o['avg'])/o['bal']
    if c not in open_: open_[c]=[o['t'],0,0,0]
    r=open_[c]; r[1]=max(r[1],w2); r[2]+=o['pnl']; r[3]+=(o['side']=='B')
    m=T(o['t'])[:2]+('b' if o['t']>1798761600000-0 else ''); mx[m]=max(mx[m],w2)
    if o['side']=='A' and (o['pos']-o['q'])*o['px']<1e-6*o['bal']: trip.append((c,*open_.pop(c),o['t2']))
print('max exposure reached by month',{k:round(v,3) for k,v in mx.items()})
hrs=np.array([(t[5]-t[1])/36e5 for t in trip]); print('trips',len(trip),'hold hours quantiles 10/25/50/75/90/95/99/max',np.round(np.quantile(hrs,[.1,.25,.5,.75,.9,.95,.99,1]),2))
b=[0,.25,.5,1,2,4,8,12,24,48,1e3]; print('hold histogram',list(zip(b,np.histogram(hrs,b)[0])))
for lo,hi in ((0,.02),(.02,.05),(.05,.1),(.1,.2),(.2,.5),(.5,.9),(.9,3)):
    k=[i for i,t in enumerate(trip) if lo<=t[2]<hi]; print('max we %.2f-%.2f'%(lo,hi),'n',len(k),'median h %.2f'%np.median(hrs[k]),'p90 %.1f'%np.quantile(hrs[k],.9),'win %.3f'%np.mean([trip[i][3]>0 for i in k]),'pnl %.0f'%sum(trip[i][3] for i in k))
# all placed close orders in historicalOrders
od={}
for f in [D+'orders.json']+glob.glob('orders_*.json'):
    for r in json.load(open(f)): od.setdefault(r['order']['oid'],r['order'])
ok=bad=0;qq=0
ev3=sorted(O,key=lambda o:o['t'])
for i,x in sorted(od.items()):
    if x['side']!='A' : continue
    c=x['coin'];t=x['timestamp'];p=0;a=0;bb=None
    for h in O:
        pass
    # state from fills strictly before the placement
    ps=0;av=0
    for f in fills:
        if f['coin']!=c or f['time']>t: continue
        s=float(f['sz']);q=float(f['px'])
        if f['side']=='B': av=(av*ps+s*q)/(ps+s);ps+=s
        else:
            ps-=s
            if ps<1e-9: ps=av=0
    bb=H[bisect.bisect([h[0] for h in H],t)-1][1]-186
    px=float(x['limitPx']);tk=float('%.10g'%tick(c,px));d6=10**(6-META[c]['szDecimals'])
    pr=close_px(int(av*d6+1e-6)/d6,ps*av/bb,tk,.01346,.00463,1.248) if ps else 0
    g=abs(pr-px)<tk/10; g2=abs(ps-float(x['origSz']))<1e-6
    ok+=g;qq+=g2;bad+=1
    if not(g and g2): print('  mismatch',T(t),c,'placed',px,x['origSz'],'pred',pr,round(ps,4),x['cloid'][2:6])
print('placed closes',bad,'price exact',ok,'size = whole position',qq)
print({k:META[k]['maxLeverage'] for k in ('TAO','VVV','LIT','ZEC','HYPE','NEAR','ONDO','XMR','PUMP','ETHFI','IP')})
