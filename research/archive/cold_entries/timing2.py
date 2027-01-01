# rank first, then wait for that one coin's gate. Scored on closes where the wallet was flat.
from pick3 import *
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from timing import bars,buy,mid
bars=np.array(bars);fl=bars<mid
D=cl/LOW()-1;D=D[:,bars]
nb=[buy.get(i+1,[]) for i in bars];anyb=np.array([bool(b) for b in nb]);j=np.arange(len(bars))
out=[];LL={s:LR(s)[:,bars] for s in(60,120,180,240,360,480)};VV={v:VO(v)[:,bars] for v in(720,1440,2880,5760)}
for vs,V in VV.items():
    r=np.argsort(np.argsort(-nz(V),0),0)
    for keep in(8,10,12,15,18,22,26,30,40,55):
        for s,X in LL.items():
            top=np.where(r<keep,nz(X),-1).argmax(0);d=D[top,j];same=np.array([t_ in b for t_,b in zip(top,nb)])
            for g in(.0175,.02,.0225,.025):
                sg=d<=g;res=[]
                for q in(fl,~fl):
                    P=same[sg&q].mean() if (sg&q).any() else 0;R=(same&sg&q).sum()/(anyb&q).sum();res+=[2*P*R/(P+R+1e-9),P,R,(anyb[sg&q]).mean(),(anyb[~sg&q]).mean(),(sg&q).sum()/q.sum()]
                out.append((*np.round(res,2),vs,keep,s,g))
print('tried',len(out),'base buy rate',anyb[fl].mean().round(3),anyb[~fl].mean().round(3))
print('F1 P R buy|signal buy|nosignal signalshare  x2(fit,confirm) volspan keep lrspan gate')
for o in sorted(out,reverse=True)[:8]:print(*[float(x) for x in o])
print('best confirm',*[float(x) for x in max(out,key=lambda o:o[6])])
# why idle: position of the actual waits
top=np.where(np.argsort(np.argsort(-nz(VV[1440]),0),0)<18,nz(LL[240]),-1).argmax(0);d=D[top,j]
for a,b in((-1,-.05),(-.05,-.02),(-.02,0),(0,.01),(.01,.02),(.02,.03),(.03,.05),(.05,.1),(.1,1)):
    q=(d>a)&(d<=b);print(f'top coin {a:+.2f}..{b:+.2f} vs low EMA: closes {q.sum()}, bought next 15m {anyb[q].mean():.2f}')
