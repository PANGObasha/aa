import datetime as dt,numpy as np
from collections import defaultdict,Counter
from base import *
U=lambda t:dt.datetime.fromtimestamp(t/1e3,dt.UTC).strftime('%m-%d %H:%M:%S')
last={}
for o in orders:
    d=last.setdefault(o['order']['oid'],dict(o['order'],ev={})); d['ev'][o['status']]=o['statusTimestamp']
L=sorted(last.values(),key=lambda d:d['timestamp'])
print('INITIAL orders')
for d in L:
    if typ(d) in(0,1):print(U(d['timestamp']),d['coin'],typ(d),d['limitPx'],d['origSz'],{k:round((v-d['timestamp'])/6e4,1) for k,v in d['ev'].items() if k!='open'})
# ladders: group type 4/5/6 per coin within same hour; exact fit of spacing vs exposure
rows=[];lad=defaultdict(list)
for d in L:
    if typ(d) in(4,5,6):lad[d['coin'],d['timestamp']//3600000].append(d)
print('ladders',len(lad),Counter(len(v) for v in lad.values()))
print('minute of placement',np.percentile([d['timestamp']%3600000/6e4 for d in L if typ(d) in(4,5,6)],[5,25,50,75,95]).round(1))
