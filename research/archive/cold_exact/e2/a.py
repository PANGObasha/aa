from l import *
import collections,datetime as dt
print(type(F),len(F)); print(F[0]); 
c=collections.Counter((str(f.get('cloid'))[2:6],f['side'],f['dir']) for f in F);print(c)
for n in ['state','portfolio','orders','open_orders','funding','spot_state']:
    s=json.load(open(D+n+'.json'));print(n,json.dumps(s)[:1500])
m=json.load(open(L+'hl_meta.json'));print(json.dumps(m)[:600])
T=lambda t:dt.datetime.utcfromtimestamp(t/1000).strftime('%m-%d %H:%M:%S.%f')[:-3]
print(T(min(f['time'] for f in F)),T(max(f['time'] for f in F)))
for f in sorted(F,key=lambda f:f['time']):
    k=str(f.get('cloid'))[2:6]
    if k in('0008','0009') : print(T(f['time']),k,f['coin'],f['px'],f['sz'],f['startPosition'],f['closedPnl'],f['crossed'],f['oid'])
