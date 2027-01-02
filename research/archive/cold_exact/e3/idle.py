import numpy as np,trips,fit2,json
from picks import P
from ex2 import Q,ent,lo
from r1m import D,ema
al=trips.load();pos=[(r['t'],r['end'] or 9e18) for r in al]
H={}
for p in('/home/user/aa/research/data/0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11/orders.json','ho.json'):
    for q in json.load(open(p)):
        o=q['order']
        if (o['cloid'] or '')[2:6]=='0000':
            h=H.setdefault(o['oid'],dict(coin=o['coin'],t=o['timestamp'],end=None))
            if q['status']!='open':h['end']=q['statusTimestamp']
m0=(lo+540*60000)//60000;m1=Q[-1]['t']//60000;tot=agree=0;out=[]
for m in range(m0,m1+1):
    a,b=m*60000,m*60000+60000
    if any(s<b and e>a-5000 for s,e in pos):continue   # holding
    o=[h for h in H.values() if h['t']<b and (h['end'] or 9e18)>a]
    t=a;V=[ema(c,2,t,520) for c in ent];L=np.array([ema(c,1,t,119) for c in ent]);k=np.argsort(-np.array(V))[:24]
    c=max(k,key=lambda i:L[i]);c=ent[c]
    low=min(ema(c,3,t,s) for s in(204,521,(204*521)**.5));i=m-D[c][0]//60000
    e0=D[c][3][i-1]/(low*1.0217)-1
    out.append((m,c,e0,o[0]['coin'] if o else None))
g=[x for x in out if x[3]];w=[x for x in out if not x[3]]
print('idle minutes',len(out),'| with a resting first order',len(g),'same coin as leader',sum(x[1]==x[3] for x in g),'| without an order',len(w),'of which the leader was NOT ready (>0.2%)',sum(x[2]>.002 for x in w),', ready',sum(x[2]<=.002 for x in w))
for x in w:
    if x[2]<=.002:print(trips.T(x[0]*60000),x[1],'%.2f%%'%(x[2]*100),end=' ; ')
print()
for x in g:
    if x[1]!=x[3]:print(trips.T(x[0]*60000),'leader',x[1],'%.2f%%'%(x[2]*100),'order',x[3],end=' ; ')
print('\nreadiness of the leader in no-order minutes, smallest:',sorted(round(x[2]*100,2) for x in w)[:25])
