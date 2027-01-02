from st import *
import numpy as np
R=json.load(open('hl/IP_1h_06-06.json'))
# EMA upper from hourly closes
def ema(s):
    a=1-(1-2/(s+1))**60;e=None;o={}
    for r in R:
        c=float(r['c']);e=c if e is None else e+a*(c-e);o[r['t']]=e
    return o
E0,E1=ema(300),ema(360)
for r in R:
    if '06-27 12'<=T(r['t'])[:8]<='06-29 10': print(T(r['t'])[:11],r['o'],r['h'],r['l'],r['c'],'U(prev) %.5f U*1.021 %.5f'%(max(E0[r['t']-3600000],E1[r['t']-3600000]),1.021*max(E0[r['t']-3600000],E1[r['t']-3600000])))
pos=0;avg=0
import bisect
# every balance / position event in window with ratio
i0=[i for i,e in enumerate(ev) if '06-27 15:4'<=T(e[0])<='06-29 10:3']
bal=None
b=[h for h in H if '06-27 15:4'<=T(h[0])<='06-29 10:3']
last=None;ps={}
cur=None
for h in b:
    if h[2] is not None: cur=h[2].get('IP',0)
    # avg at time
    o=[x for x in O if x['coin']=='IP' and x['t']<=h[0]][-1]
    a=o['avg'] if o['side']=='A' else (o['pos']*o['avg']+o['n'])/(o['pos']+o['q'])
    if cur is not None:
        r=cur*a/h[1]/1.248
        if last is None or abs(r-last)>.0005: print(T(h[0])[:14],'pos',round(cur,1),'bal %.0f'%h[1],'ratio %.4f'%r)
        last=r
