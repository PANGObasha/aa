# coin choice at entry on 15m OKX: choose spans and volume cut on Feb-Jun, confirm Jul-Nov 1
from gate2 import *
SP=1782864000000 # 2026-07-01
cs=sorted(K);T0=int(min(K[c][0,0] for c in cs));N=int((CUT-T0)//M)
def grid(f):
    X=np.full((len(cs),N),np.nan)
    for k,c in enumerate(cs):
        v=f(K[c]);i=((K[c][:,0]-T0)//M).astype(int);X[k,i]=v
    return X
def ew(x,mins):
    a=1-(1-2/(mins+1))**15;o=np.empty(len(x));e=x[0]
    for i,v in enumerate(x):e+=a*(v-e);o[i]=e
    return o
I=[(o['t'],cs.index(o['coin']),o['lim']) for o in seq if o['ty']==0 and o['coin'] in K and o['t']>T0+12*864e5]
t=np.array([x[0] for x in I]);who=np.array([x[1] for x in I]);ix=((t-T0)//M-1).astype(int);n=np.arange(len(I));tr=t<SP
if __name__=='__main__':
    print('coins',len(cs),'entries',len(I),'fit',tr.sum())
    LR={s:grid(lambda a:ew(np.log(a[:,2]/a[:,3]),s))[:,ix] for s in (30,60,120,180,240,360,480,720,1080,1440,2160,2880)}
    VO={s:grid(lambda a:ew(a[:,7],s))[:,ix] for s in (60,360,720,1440,2880,5760)}
    out=[]
    for vs,V in VO.items():
        V=np.nan_to_num(V,nan=-1);vr=np.argsort(np.argsort(-V,0),0)
        for keep in (6,8,10,12,15,18,21,25,30,40,60):
            for s,X in LR.items():
                Y=np.nan_to_num(np.where(vr<keep,X,-1),nan=-1);rk=(Y>Y[who,n]).sum(0)+1;ok=vr[who,n]<keep
                h=ok&(rk==1);h3=ok&(rk<=3);out.append((h[tr].mean().round(3),h[~tr].mean().round(3),h3[tr].mean().round(2),h3[~tr].mean().round(2),vs,keep,s))
    print('tried',len(out),'top1 fit, top1 confirm, top3 fit, top3 confirm, volspan, keep, lrspan')
    print(*sorted(out,reverse=True)[:12],sep='\n');print('best on confirm',max(out,key=lambda x:x[1]))
    print('no volume cut',*[x for x in out if x[5]==60 and x[4]==1440],sep='\n')
    vr=np.argsort(np.argsort(-np.nan_to_num(VO[1440],nan=-1),0),0);print('volume rank of chosen',np.percentile(vr[who,n]+1,[5,25,50,75,95,99]))
