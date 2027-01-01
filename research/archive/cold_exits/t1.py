from base import *
from collections import Counter,defaultdict
import datetime as D
d=lambda t:D.datetime.fromtimestamp(t/1000,D.timezone.utc).strftime('%m-%d %H:%M')
g=defaultdict(list)
for f in fills: g[ty(f["cloid"] if "cloid" in f else None)].append(f)
for k,v in sorted(g.items()):
    print(hex(k) if k>=0 else k,len(v),"orders",len({f['oid'] for f in v}),Counter(f['dir'] for f in v),"taker %.2f"%(sum(f['crossed'] for f in v)/len(v)),"pnl %.0f"%sum(float(f['closedPnl']) for f in v),"fee %.0f"%sum(float(f['fee']) for f in v),"lossfills",sum(float(f['closedPnl'])<0 for f in v),d(v[0]['time']),d(v[-1]['time']))
print(len(fills),d(fills[0]['time']),d(fills[-1]['time']))
o=raw("orders"); c=Counter((hex(ty(x['order']['cloid'])),x['order']['side'],x['order']['tif'],x['status']) for x in o)
for k,v in sorted(c.items()): print(k,v)
print(raw("state"))
for x in raw("open_orders"): print(x['coin'],x['side'],x['limitPx'],x['sz'],x['cloid'][:6],x['reduceOnly'],x['tif'])
