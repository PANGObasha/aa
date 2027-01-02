# the vault's coin list without hindsight: on each day only coins it had already entered before that day
import json
from cmp import *
f=[x for x in json.load(open('/home/user/aa/research/data/0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11/fills.json')) if x['time']<END]
first={}
for x in f:
    if x['coin'][0]!='@':first[x['coin']]=min(first.get(x['coin'],9e18),x['time'])
import collections;print('first entries per month',sorted(collections.Counter(str(np.datetime64(t,'ms'))[:7] for t in first.values()).items()))
vol=None
def gated(q,known):  # re-rank inside the coins known at the time
    x=np.full((3,)+m['c'].shape,np.nan)
    for k,c in enumerate(m['coins']):x[:,k,((bars[c][:,0]-m['t0'])//BAR).astype(int)]=bars[c][:,[2,3,5]].T
    v=np.nan_to_num(ema(x[2],per_bar(1440)))*known;sp=np.nan_to_num(ema(np.log(x[0]/x[1]),per_bar(180)))
    L=(np.argsort(np.argsort(-v,0,'stable'),0)<15)&(v>0);return {**m,'liquid':L,'best':np.where(L,sp,-1).argmax(0)}
tt=m['t0']+(np.arange(N)+1)*BAR;K=np.array([tt>first.get(c,9e18) for c in m['coins']]);ALL=np.ones_like(K)
for s in('2026-03-01','2026-04-01','2026-05-01','2026-07-01'):
    a=int((np.datetime64(s,'ms').astype(int)-m['t0'])//BAR);F=np.repeat(K[:,a:a+1],N,1)
    print(s,'coins known',F[:,0].sum());say('  full 48 list (hindsight)',simulate(gated(m,ALL),RULE,a));say('  known so far, growing',simulate(gated(m,K),RULE,a));say('  frozen at the start',simulate(gated(m,F),RULE,a))
