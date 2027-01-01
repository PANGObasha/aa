# entry gate error against a fixed-% baseline, long idle gaps, type-3 trailing adds
from gate3 import *
d=(px/np.minimum(np.minimum(at(180),at(420)),at(275))-1)*1e4;ok=np.isfinite(d)
for nm,q in(('Feb-Jun',tr),('Jul-Nov1',~tr)):
    q=q&ok;print(nm,q.sum(),'entry vs low EMA bps pct 5/25/50/75/95/99',np.percentile(d[q],[5,25,50,75,95,99]).round(),'above 215:',(d[q]>215).mean().round(3),'above 250:',(d[q]>250).mean().round(3),'within 10bp of 195',(abs(d[q]-195)<10).mean().round(3),'maker only',(abs(d[q&~tk]-195)<10).mean().round(3))
m=np.array([(CL[who,ix]/em(275)[who,ix]-1)*1e4]) # not used in fit
# random closes in the same coin within 3 days
rng=np.random.default_rng(0);lowg=np.minimum(np.minimum(em(180),em(420)),em(275));z=[]
for k,i in zip(who,ix):
    j=np.clip(i+rng.integers(-288,288,20),0,N-1);z+=list((CL[k,j]/lowg[k,j]-1)*1e4)
z=np.array(z);z=z[np.isfinite(z)];print('random closes same coin +-3d: below 215bp',(z<215).mean().round(3),'within 10bp of 195',(abs(z-195)<10).mean().round(3))
# 24h return and RSI at entry, BTC 4h return
from features import rsi
b=cs.index('BTC')
rr=[];rs=[];rb=[];bb=[]
RS={k:rsi(CL[k][np.isfinite(CL[k])]) for k in set(who)}
off={k:np.flatnonzero(np.isfinite(CL[k]))[0] for k in set(who)}
for k,i in zip(who,ix):
    rr.append(CL[k,i]/CL[k,i-96]-1);j=i-off[k]
    if 0<=j<len(RS[k]):rs.append(RS[k][j])
    rb.append(CL[b,i]/CL[b,i-16]-1)
print('at entry: 24h return pct 10/50/90',np.nanpercentile(rr,[10,50,90]).round(3),'RSI15m',np.percentile(rs,[10,50,90]).round(0),'BTC 4h up share',np.nanmean(np.array(rb)>0).round(2),'RSI<30 share',np.mean(np.array(rs)<30).round(3))
# ATR distance of first add
