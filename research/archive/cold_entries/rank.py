# which coin: rank of the chosen coin among all traded coins by log-range / volume / return at entry (HL 1h)
from vol import *
I=[(o['t'],o['coin']) for o in seq if o['ty']==0 and o['coin'] in C and o['t']>1780617600000+20*24*H]
# keep only trip starts where coin differs from previous entry or all
cs=sorted(C);T0=1780617600000;N=(CUT-T0)//H
def grid(f):
    M=np.full((len(cs),N),np.nan)
    for k,c in enumerate(cs):
        v=f(C[c][1]);i=(C[c][2]-T0)//H;ok=(i>=0)&(i<N);M[k,i[ok]]=v[ok]
    return M
G={}
for s in (1,2,4,6,12,24,48):G[f'lr{s}']=grid(lambda x:ema(np.log(x[:,1]/x[:,2]),s))
for s in (6,24,72,168):G[f'vol{s}']=grid(lambda x:ema(x[:,4]*x[:,3],s))
def ret(n):
    return lambda x:-np.r_[np.full(n,np.nan),x[n:,3]/x[:-n,3]-1]
for s in (1,4,24):G[f'drop{s}']=grid(ret(s))
idx=np.array([(t-T0)//H-1 for t,_ in I]);who=np.array([cs.index(c) for _,c in I])
print('n',len(I),'coins',len(cs))
for k,M in G.items():
    X=M[:,idx];v=X[who,np.arange(len(I))];rk=(X>v).sum(0)+1
    print(k,'rank pct',np.percentile(rk,[10,25,50,75,90]),'top1',(rk==1).mean().round(2),'top3',(rk<=3).mean().round(2))
best=[]
for vs in (6,24,72,168):
    V=G[f'vol{vs}'][:,idx];vr=np.argsort(np.argsort(-np.nan_to_num(V,nan=-1),0),0)
    for keep in (5,8,10,12,15,18,20,25,30,40,55):
        for s in (1,2,4,6,12,24,48):
            X=np.where(vr<keep,G[f'lr{s}'][:,idx],-1);X=np.nan_to_num(X,nan=-1);top=X.argmax(0);rk=(X>X[who,np.arange(len(I))]).sum(0)+1
            inn=vr[who,np.arange(len(I))]<keep
            best.append(((top==who).mean().round(3),(inn&(rk<=3)).mean().round(3),inn.mean().round(2),vs,keep,s))
print(*sorted(best,reverse=True)[:12],sep='\n')
