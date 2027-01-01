import pickle,numpy as np,datetime as dt
from collections import Counter
cs,t,who,lrs,vos,dist=pickle.load(open('p3.pkl','rb'));n=np.arange(len(t));nz=lambda x:np.nan_to_num(x,nan=-1)
mo=np.array([dt.datetime.fromtimestamp(x/1e3,dt.UTC).month for x in t]);tr=mo<7
vr=np.argsort(np.argsort(-nz(vos[1440]),0),0)
def pick(keep,g,s,ban=None):
    return nz(np.where((vr<keep)&(dist<=g),lrs[s],-1))
Y=pick(18,.025,240);top=Y.argmax(0);h=top==who
first={k:t[who==k].min() for k in range(len(cs)) if (who==k).any()}
for m in range(2,12):
    q=mo==m;print(m,q.sum(),'top1',h[q].mean().round(2),'chosen dist>gate',(dist[who,n][q]>.025).mean().round(2),'chosen vol rank p95',np.percentile(vr[who,n][q]+1,95),'wrong picks',Counter(cs[k] for k in top[q&~h]).most_common(4),'missed',Counter(cs[k] for k in who[q&~h]).most_common(3),[max((( (pick(k,.025,s).argmax(0)==who)[q].mean().round(2)),k,s) for k in(12,18,25,55) for s in(60,120,240,480))])
# why wrong: margin between top and chosen, volatility
a=Y[top,n];b=lrs[240][who,n];x=~h
print('wrong: chosen out of volume cut',(vr[who,n][x]>=18).mean().round(2),'chosen above gate',(dist[who,n][x]>.025).mean().round(2),'range within 10% of top',((b/a)[x]>.9).mean().round(2),'top within .5pt of gate',(dist[top,n][x]>.015).mean().round(2))
# repeat coins counted once: only starts where coin differs from previous trip's coin
sw=np.r_[True,who[1:]!=who[:-1]];print('switches',sw.sum(),'top1 on switches fit/confirm',h[sw&tr].mean().round(2),h[sw&~tr].mean().round(2),'baseline repeat last coin: 1-',(1-sw.mean()).round(2))
prev=np.r_[-1,who[:-1]]
print('volume baseline top1 by volume',np.mean(nz(vos[1440]).argmax(0)==who).round(3),'among gate+top18 random',np.mean(1/np.maximum(1,((vr<18)&(dist<=.025)).sum(0))).round(3))
# scored variant (newer versions): min-max normalised weights, over whole list
def mm(x,hi=True):
    a=np.nanmin(x,0);b=np.nanmax(x,0);z=(x-a)/(b-a);return nz(z if hi else 1-z)
out=[]
for s in(60,120,240,480):
  for w1 in(0,.1,.2,.3,.5):
    for w2 in(0,.1,.2,.3,.5,.7):
        sc=(1-w1-w2)*mm(lrs[s])+w1*mm(np.where(np.isfinite(vos[1440]),vos[1440],np.nan))+w2*mm(dist,False)
        for g in(.025,9):
            z=np.where(dist<=g,sc,-1);z=np.where(vr<(18 if w1==0 else 99),z,-1);c=z.argmax(0)==who;out.append((c[tr].mean().round(3),c[~tr].mean().round(3),s,w1,w2,g,*[c[mo==m].mean().round(2) for m in(7,8,9,10)]))
print('scored variants',len(out),*[tuple(map(float,o)) for o in sorted(out,reverse=True)[:5]],'by confirm',*[tuple(map(float,o)) for o in sorted(out,key=lambda o:-o[1])[:4]],sep='\n')
