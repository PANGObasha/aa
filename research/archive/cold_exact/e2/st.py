"""Event stream: balance, position, avg before each order."""
from l import *
from collections import defaultdict
import datetime as dt, bisect
T=lambda t:dt.datetime.fromtimestamp(t/1000,dt.timezone.utc).strftime('%m-%d %H:%M:%S.%f')[:-3]
fills=in_order([f for f in F if ':' not in f['coin'] and f['coin'][0]!='@' and '/' not in f['coin']])
led=json.load(open(L+'e2/ledger.json')); funding=json.load(open(L+'e2/funding.json'))
META={m['name']:m for m in json.load(open(L+'hl_meta.json'))}
def flow(x):
    e=x['delta'];k=e['type']
    if k in('vaultCreate','vaultDeposit'): return float(e['usdc'])
    if k=='vaultWithdraw': return -float(e['netWithdrawnUsd'])-float(e.get('commission',0))-float(e.get('closingCost',0))*0
    return -float(e['usdc'])
ev=[(x['time'],0,0,flow(x),x) for x in led]+[(x['time'],1,0,float(x['delta']['usdc']),x) for x in funding]+[(f['time'],2,i,0,f) for i,f in enumerate(fills)]
ev.sort(key=lambda e:e[:3])
bal=0;pos=defaultdict(float);avg=defaultdict(float);O={};H=[]
for t,k,_,v,x in ev:
    if k<2: bal+=v
    else:
        c=x['coin'];sz=float(x['sz']);px=float(x['px'])
        if x['oid'] not in O:
            O[x['oid']]=dict(oid=x['oid'],t=t,coin=c,side=x['side'],ty=(x.get('cloid') or '')[2:6],pos=pos[c],avg=avg[c],bal=bal,q=0,n=0,pnl=0,fills=0,taker=x['crossed'],npos=sum(p>1e-9 for p in pos.values()),px0=px,pos0=float(x['startPosition']))
        o=O[x['oid']]
        o['q']+=sz;o['n']+=sz*px;o['pnl']+=float(x['closedPnl']);o['t2']=t;o['fills']+=1;o['lastpx']=px
        bal+=float(x['closedPnl'])-float(x['fee'])
        if x['side']=='B': avg[c]=(avg[c]*pos[c]+sz*px)/(pos[c]+sz);pos[c]+=sz
        else:
            pos[c]-=sz
            if pos[c]<1e-9: pos[c]=0;avg[c]=0
    H.append((t,bal,pos.copy() if k==2 else None,None))
O=list(O.values())
for o in O: o['px']=o['n']/o['q'];o['we']=o['pos']*o['avg']/o['bal']
if __name__=='__main__':
    print(len(led),len(fills),bal,dict((k,v) for k,v in pos.items() if v),dict((k,v) for k,v in avg.items() if v))
    print(set(x['delta']['type'] for x in led), T(led[0]['time']),T(led[-1]['time']))
    Ts=[h[0] for h in H]
    p=dict(json.load(open(__import__('glob').glob(L+'e2/port_*')[0])))
    for t,a in p['allTime']['accountValueHistory'][-60:]:
        i=bisect.bisect(Ts,t)-1
        if i>=0: print(T(t),a,round(H[i][1],1),round(float(a)-H[i][1]))
    c=defaultdict(float)
    bad=[o for o in O if abs(o['pos']-o['pos0'])>1e-6]; print('pos mismatch',len(bad),[(T(o['t']),o['coin'],o['pos'],o['pos0']) for o in bad[:10]])
    for o in O: c[T(o['t'])[:2],o['ty'],o['side']]+=1
    for k in sorted(c): print(k,c[k])
