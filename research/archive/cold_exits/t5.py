import json
from collections import defaultdict
x=json.load(open("/home/user/aa/research/data/0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11/orders.json"))
S={}
for y in x:
    o=y['order']; S.setdefault(o['oid'],o)
g=sorted(S.values(),key=lambda o:o['timestamp'])
B=[];last=0
for o in g:
    if o['side']!='B': continue
    if B and o['timestamp']-last<3000 and B[-1][-1]['coin']==o['coin']: B[-1].append(o)
    else: B.append([o])
    last=o['timestamp']
L=[b for b in B if len({o['cloid'][2:6] for o in b})>=1 and len(b)>=5]
print(len(S),len(B),len(L))
# within a full ladder sorted by price desc: implied avg & size chain. pos before first grid order = q0/1.33
import itertools
out=[]
for b in L:
    v=sorted([(float(o['limitPx']),float(o['origSz']),int(o['cloid'][2:6],16)) for o in b],reverse=True)
    out.append((b[0]['coin'],b[0]['timestamp'],v))
json.dump(out,open("lad.json","w"))
for c,t,v in out[:6]+out[-6:]: print(c,t,v)
