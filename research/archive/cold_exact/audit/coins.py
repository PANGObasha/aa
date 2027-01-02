import json,tomllib,glob,os,numpy as np
from collections import defaultdict
C=tomllib.load(open('/home/user/aa/live/config.toml','rb'));grp={c:g for g,v in C['pairs'].items() for c in v['coins']}
F=json.load(open('fills_all.json'));pnl=defaultdict(float);n=defaultdict(int);ent=defaultdict(int);last={}
import time
for f in F:
    c=f['coin'];pnl[c]+=float(f['closedPnl'])-float(f['fee']);n[c]+=1;last[c]=max(last.get(c,0),f['time'])
    if f['side']=='B' and abs(float(f['startPosition']))<1e-9: ent[c]+=1
tot=sum(pnl.values());print('total net',round(tot))
d=json.load(open('../inst.json'));d=d['data'] if isinstance(d,dict) else d
I={x['instId'][:-10]:x for x in d if x['instId'].endswith('-USDT-SWAP')};print('inst fields',list(next(iter(I.values()))))
for c,p in sorted(pnl.items(),key=lambda z:-z[1]):
    k=c[1:] if c[0]=='k' and c[1:].isupper() else c
    x=I.get(k);print(f"{c:9} pnl {p:9.0f} {100*p/tot:6.1f}% entries {ent[c]:4d} last {time.strftime('%m-%d',time.gmtime(last[c]/1e3))} group {grp.get(k)} okx {bool(x)}",(x['ctVal'],x['minSz'],x['lotSz'],x.get('lever'),x.get('state')) if x else '')
print('configured but never traded',[c for c in grp if c not in pnl and 'k'+c not in pnl]); print('configured but not in inst',[c for c in grp if c not in I])
