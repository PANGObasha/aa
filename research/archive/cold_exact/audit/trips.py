from ladder import *
tr=[]
for c,tt in by.items():
    cur=None
    for t in sorted(tt):
        r=list(tt[t]);s=None
        while r:
            if s is None: 
                i=bisect.bisect_left(P[c],(t,-1));s=P[c][i-1][1] if i else 0.
            i=min(range(len(r)),key=lambda i:abs(float(r[i]['startPosition'])-s));f=r.pop(i);s=float(f['startPosition'])
            if s<1e-9 or cur is None:cur=[t,c,0.,0.,0.,None];tr.append(cur)
            s=round(s+(1 if f['side']=='B' else -1)*float(f['sz']),8)
            cur[2]+=float(f['closedPnl'])-float(f['fee'])
            pp=pos(c,t);cur[3]=max(cur[3],pp[1]*pp[2]/bal(t));cur[4]=max(cur[4],s*pp[2])
            if s==0:cur[5]=t
cl=[x for x in tr if x[5]]
print('trips',len(tr),'closed',len(cl),'wins',sum(x[2]>0 for x in cl),round(sum(x[2]>0 for x in cl)/len(cl)*100,2),'net closed',round(sum(x[2] for x in cl)))
for name,i in(('exposure',3),('dollars',4)):
    z=sorted(cl,key=lambda x:-x[i])[:14];print('14 largest by',name,round(sum(x[2] for x in z)))
for th in(1.0,.9,1.13,1.1):z=[x for x in cl if x[3]>=th];print('exposure>=',th,len(z),round(sum(x[2] for x in z)),[(time.strftime('%m-%d',time.gmtime(x[0]/1e3)),x[1],round(x[2]),round(x[3],2),round((x[5]-x[0])/36e5,1)) for x in z])
print('worst',[(time.strftime('%m-%d',time.gmtime(x[0]/1e3)),x[1],round(x[2]),round(x[3],2)) for x in sorted(cl,key=lambda x:x[2])[:12]])
n=Counter(x[1] for x in tr);print('trips by coin',n.most_common(25));
# equity (realised, flow adjusted) drawdown in Dec using 1h lows
ms=36e5;t=1796083200000;g=1.;peak=0;dd=0
import functools
K={}
def low(c,t):
    if c not in K:
        fn=L+f'e1/hl1h/{c}.json';K[c]={k['t']:(float(k['l']),float(k['c'])) for k in json.load(open(fn))} if os.path.exists(fn) else {}
    return K[c].get(t)
fl=sorted((x['time'],-float(x['delta']['requestedUsd']) if x['delta']['type']=='vaultWithdraw' else float(x['delta']['usdc'])*(-1 if x['delta']['type']=='vaultDistribution' else 1)) for x in json.load(open(L+'e1/ledger.json')))
shares=1.;prev=None;out=[]
def eq(t,use):
    v=bal(t)
    for c in P:
        _,s,a=pos(c,t)
        if s>0:
            k=low(c,(t//3600000)*3600000-(3600000 if t%3600000==0 else 0))
            if k: v+=s*(k[use]-a)
            else: global missing;missing=c
    return v
missing=None;unit=1.;last=None
while t<1798848000000:
    e=eq(t,1);el=eq(t,0);flow=sum(a for tt,a in fl if t-ms<tt<=t)
    if last: unit*= (e-flow)/last
    last=e;peak=max(peak,unit);x=1-unit*el/e/peak
    if x>dd:dd=x;w=t
    t+=int(ms)
print('max drawdown since 1 Dec, hourly lows',round(dd*100,1),time.strftime('%m-%d %H',time.gmtime(w/1e3)),'missing candles',missing)
