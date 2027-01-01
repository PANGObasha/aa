# when does the next trip start after the previous ends; switches of coin
from ladder import *
tr=[];open_={};end=None;prev=None;rows=[]
for o in seq:
    c=o['coin']
    if o['side']=='B' and o['psize']<1e-9 and o['ty'] in(0,1):
        if end and not open_:rows.append((o['t'],(o['t']-end)/6e4,c==prev,c))
        open_[c]=o['t']
    if o['side']=='A' and abs(o['psize']-o['q'])<1e-6*max(1,o['psize']):
        open_.pop(c,None);end=o['t1'];prev=c
g=np.array([r[1] for r in rows]);s=np.array([r[2] for r in rows])
print(len(g),'gap min pct',np.percentile(g,[5,25,50,75,90,95]).round(1),'same coin',s.mean().round(3))
print('same gap',np.percentile(g[s],[10,50,90]).round(1),'diff gap',np.percentile(g[~s],[10,50,90]).round(1))
print('total days flat',g.sum()/1440)
m=np.array([r[0]%3600000/6e4 for r in rows]);print('minute in hour hist',np.histogram(m,12)[0]);m=np.array([r[0]%900000/6e4 for r in rows]);print('minute in 15m hist',np.histogram(m,5)[0]);print('sec in min',np.histogram([r[0]%60000/1e3 for r in rows],6)[0])
f0=[o for o in seq if o['ty']==0];print('initial: taker share orders',np.mean([o['taker']>0 for o in f0]))
