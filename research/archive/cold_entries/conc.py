from ladder import *
# concurrent positions and coins over time (pre Nov)
cur={};ev=[]
from collections import Counter
bym=defaultdict(Counter);mx=defaultdict(list)
pos={}
for f in fills:
    if f['coin'][0]=='@':continue
    s=float(f['startPosition'])+(1 if f['side']=='B' else -1)*float(f['sz'])
    if s>1e-9:pos[f['coin']]=s
    else:pos.pop(f['coin'],None)
    k=U(f['time'])[:2]+('a' if U(f['time'])[3:5]<'16' else 'b')
    if typ(f)==0: mx[k].append(len(pos)); bym[k][f['coin']]+=1
for k in sorted(mx):print(k,'pos count after entry',sorted(Counter(mx[k]).items()),'coins',len(bym[k]),bym[k].most_common(14))
