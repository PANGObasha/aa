from base import *
from collections import defaultdict
import datetime as D
d=lambda t:D.datetime.fromtimestamp(t/1000,D.timezone.utc).strftime('%m-%d %H:%M')
o=defaultdict(list)
for f in fills: o[f['oid']].append(f)
print("NO-CLOID / UNSTUCK / TRAIL / AUTO orders")
for k,v in o.items():
    t=ty(v[0]['cloid'] if 'cloid' in v[0] else None)
    if t in(-1,8,9):
        sz=sum(float(f['sz']) for f in v); n=sum(float(f['sz'])*float(f['px']) for f in v); sp=float(v[0]['startPosition']); pnl=sum(float(f['closedPnl']) for f in v)
        px=n/sz; avg=px-pnl/sz
        print(t,d(v[0]['time']),v[0]['coin'],v[0]['dir'],"liq" if 'liquidation' in v[0] else '',f"px {px:.5g} vsavg {px/avg-1:+.2%} usd {n:.0f} share {sz/sp if sp else 0:.3f} pnl {pnl:.1f}", "T" if v[0]['crossed'] else "M")
