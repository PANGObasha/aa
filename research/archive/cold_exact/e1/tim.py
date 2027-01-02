from bal import *
from trail import O as OO
import numpy as np
U={}
for x in json.load(open(D+'orders.json'))+json.load(open(H+'hist.json')):
    r=x['order'];u=U.setdefault(r['oid'],dict(t=r['timestamp'],c=r['coin'],ty=(r.get('cloid')or'______')[2:6],s=r['side'],px=float(r['limitPx']),q=float(r['origSz']),tif=r['tif'],end=None,st=None))
    if x['status']!='open': u['end']=x['statusTimestamp'];u['st']=x['status']
V=sorted(U.values(),key=lambda u:u['t']);SP=1798545600000 # 29 Dec 12:00 UTC
print('tif',{u['tif'] for u in V},len(V))
pc=lambda v:[round(float(z),1) for z in np.percentile(v,[0,10,25,50,75,90,100])] if len(v) else None
# flat -> next first ORDER placed / fill
flats=sorted(o['t1'] for o in OO.values() if o['side']=='A' and o['s1']<1e-9)
for nm,lo,hi in(('pre',0,SP),('post',SP,9e15)):
    g=[]
    for f in flats:
        n=[u for u in V if u['ty']=='0000' and u['t']>f]
        if n and f>V[0]['t'] and lo<f<hi: g.append((n[0]['t']-f)/1e3)
    print(nm,'flat->first order placed s',len(g),pc(g))
    print(nm,'0000 life cancelled',pc([(u['end']-u['t'])/1e3 for u in V if u['ty']=='0000' and u['st']=='canceled' and lo<u['t']<hi]))
    print(nm,'grid life cancelled min',pc([(u['end']-u['t'])/6e4 for u in V if u['ty'] in('0004','0005','0006') and u['st']=='canceled' and lo<u['t']<hi]))
    m=sorted({round(u['t']/1e3/2) for u in V if u['ty'] in('0004','0005') and lo<u['t']<hi});d=np.diff(m)*2;print(nm,'gap between creation waves s',pc(d[(d>2)&(d<400)]),'n/wave max',max(__import__('collections').Counter(round(u['t']/1e3/2) for u in V if lo<u['t']<hi).values()))
    sec=[(u['t']/1e3)%3600 for u in V if u['ty']=='0004' and lo<u['t']<hi]; print(nm,'seconds past hour of grid orders',pc(sec))
    e=[]
    for o in OO.values():
        if o['side']=='B' and o['s0']<=0 and lo<o['t1']<hi and o['t']>V[0]['t']:
            n=[u for u in V if u['ty']=='0007' and u['c']==o['c'] and u['t']>o['t']];n2=[u for u in V if u['ty']=='0004' and u['c']==o['c'] and u['t']>o['t']]
            if n2: e.append((n2[0]['t']-o['t'])/1e3)
    print(nm,'first fill -> first grid order s',pc(e))
# monthly fills based
R={}
fi=[o for o in OO.values() if o['ty']=='0000' and o['s0']<=0]
import bisect
for o in fi:
    j=bisect.bisect_left(flats,o['t'])-1
    if j>=0: R.setdefault(time.strftime('%y-%m',time.gmtime(o['t']/1e3)),[]).append(((o['t']-flats[j])/1e3,o['cr'],o['n']))
for k,v in R.items(): print(k,len(v),'flat->entry fill s',pc([a for a,_,_ in v]),'taker share orders %.2f notional %.2f'%(np.mean([b for _,b,_ in v]),sum(n for _,b,n in v if b)/sum(n for *_,n in v)))
al=[x for v in R.values() for x in v];print('all taker',len(al),np.mean([b for _,b,_ in al]))
g=[o for o in OO.values() if o['ty'] in('0004','0005','0006')];print('grid taker',len(g),np.mean([o['cr'] for o in g])); g=[o for o in OO.values() if o['ty']=='0003'];print('trail taker',len(g),np.mean([o['cr'] for o in g]))
# smallest change that triggered replacement at same px
best=[]
for a in V:
    if a['st']!='canceled' or a['ty'] not in('0004','0005','0006','0007'):continue
    for b in V:
        if b['c']==a['c'] and b['ty']==a['ty'] and -2e3<b['t']-a['end']<20e3 and b['px']==a['px'] and b['q']!=a['q'] and b is not a: best.append((abs(b['q']/a['q']-1),a['c'],ts(b['t']),a['px'],a['q'],b['q']))
best.sort();print(best[:6])
