"""Rebuild balance, position, average cost before every order; writes O (orders) as list of dicts."""
from base import *
from collections import defaultdict
import datetime as D
d=lambda t:D.datetime.fromtimestamp(t/1000,D.timezone.utc).strftime('%m-%d %H:%M')
led=[x for x in json.load(open("ledger.json")) if x['time']<CUT]
def flow(x):
    e=x['delta'];k=e['type']
    if k=='vaultCreate': return float(e['usdc'])
    if k=='vaultDeposit': return float(e['usdc'])
    if k=='vaultWithdraw': return -float(e['netWithdrawnUsd'])-float(e.get('commission',0))
    return -float(e['usdc'])
def build():
    ev=[(x['time'],0,flow(x),x) for x in led]+[(x['time'],1,float(x['delta']['usdc']),x) for x in funding if ':' not in x['delta']['coin']]+[(f['time'],2,i,f) for i,f in enumerate(fills)]
    ev.sort(key=lambda e:(e[0],e[1],e[2] if e[1]==2 else 0))
    bal=0;pos=defaultdict(float);avg=defaultdict(float);O={};hist=[]
    for t,k,v,x in ev:
        if k<2: bal+=v
        else:
            c=x['coin'];sz=float(x['sz']);px=float(x['px']);o=O.get(x['oid'])
            if o is None:
                o=O[x['oid']]=dict(oid=x['oid'],t=t,coin=c,side=x['side'],ty=ty(x.get('cloid')),pos=pos[c],avg=avg[c],bal=bal,q=0,n=0,pnl=0,maker=not x['crossed'],gross=sum(pos[k]*avg[k] for k in pos),npos=sum(pos[k]>1e-9 for k in pos))
            o['q']+=sz;o['n']+=sz*px;o['pnl']+=float(x['closedPnl']);o['t2']=t
            bal+=float(x['closedPnl'])-float(x['fee'])
            if x['side']=='B': avg[c]=(avg[c]*pos[c]+sz*px)/(pos[c]+sz);pos[c]+=sz
            else:
                pos[c]-=sz
                if pos[c]<1e-9: pos[c]=0;avg[c]=0
        hist.append((t,bal,x,k,dict(pos=0)))
    for o in O.values(): o['px']=o['n']/o['q'];o['we']=o['pos']*o['avg']/o['bal']
    return list(O.values()),[(h[0],h[1]) for h in hist],pos,avg
if __name__=="__main__":
    O,h,pos,avg=build()
    w=[x for x in led if x['delta']['type']=='vaultWithdraw'];print(w[0]['delta'])
    print([x for x in led if x['delta']['type']=='vaultDistribution'])
    import bisect; T=[a for a,_ in h]
    for t,a in dict(raw("portfolio"))['allTime']['accountValueHistory']:
        if t<CUT:
            i=bisect.bisect(T,t)-1; print(d(t),round(float(a)),round(h[i][1]) if i>=0 else 0)
    hit=0;n=0;usd=0;un=[]
    for o in O:
        if o['ty']==-1:
            n+=1; near=[x for x in w if abs(x['time']-o['t'])<3000]
            hit+=bool(near)
            if not near: un.append(o)
    print("no-cloid orders",n,"within 3s of a withdrawal",hit)
    for o in un: print(d(o['t']),o['coin'],round(o['n']),round(o['pnl']),f"{o['px']/o['avg']-1:+.2%}","share",round(o['q']/o['pos'],3))
