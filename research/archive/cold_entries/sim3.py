# final rule: rank first, wait for that coin's gate. Plus the same trips with coin swapped (paired), and neighbour settings
from sim2 import *
def runs(top,gate,a,b,thr=0.):
    i=a;eq=pk=1.;dd=0;T=[]
    while i<b-1:
        k=top[i]
        if not(GOOD[k,i] and GOOD[k,i+1] and DIST[k,i]<=gate):i+=1;continue
        j,g,pkc,w,ad,op=trade(k,i+1,b,thr);dd=min(dd,eq*(1+w)/pk-1);eq*=1+g;pk=max(pk,eq);T.append((i+1,j,k,g,pkc,w,ad,op));i=j
    return T,eq-1,dd
VS={v:VO(v) for v in(720,1440,2880)};LS={s:LR(s) for s in(120,180,240,360)}
def rk(V):
    R=np.full(V.shape,99);R[ok]=np.argsort(np.argsort(-nz(V[ok]),0),0);return R
RK={v:rk(V) for v,V in VS.items()}
def topof(v,keep,s,good=GOOD):return np.where((RK[v]<keep)&good,LS[s],-1).argmax(0)
okv=np.full((len(cs),N),np.nan)
for k in ok:okv[k]=last(K[cs[k]][:,0],ew(K[cs[k]][:,7],1440),M)
base=topof(1440,15,180)
for nm,a,b in(('ALL',S0,N),('Feb-Jun',S0,MID),('Jul-Nov1',MID,N)):
    print('==',nm);line('RULE',[runs(base,.0195,a,b)])
    nb=[runs(topof(v,k,s),g,a,b) for v in VS for k in(12,15,18,22) for s in LS for g in(.0175,.0195,.0225)];line('144 neighbour settings',nb)
    line('random, always in',[run('random in list',a,b,np.random.default_rng(d)) for d in range(200)])
    line('random, gate+volume',[run('random, gate+volume',a,b,np.random.default_rng(d)) for d in range(200)])
RKo=rk(okv);line('RULE w/ OKX volume',[runs(np.where((RKo<15)&GOOD,LS[180],-1).argmax(0),.0195,S0,N)])
line('RULE 5bp through',[runs(base,.0195,S0,N,5e-4)])
T,_,_=runs(base,.0195,S0,N);print('worst trips',[(U(T0+x[0]*M)[:8],cs[x[2]],round(100*x[3],1),round(100*x[5],1),round((x[1]-x[0])/4)) for x in sorted(T,key=lambda x:x[5])[:5]],'in market',round(sum(x[1]-x[0]+1 for x in T)/(N-S0),2))
# paired: at the wallet's own trip starts swap the coin
rng=np.random.default_rng(1);rows=[]
for a,k,_ in I:
    i=int((a-T0)//M)-1
    if i+2>=N or not(GOOD[k,i] and GOOD[k,i+1]):continue
    good=np.flatnonzero(GOOD[:,i]&GOOD[:,i+1]);f=lambda q:trade(q,i+1,N)
    w=f(k);z=[f(q) for q in rng.choice(good,8)];zz=np.flatnonzero((RK[1440][:,i]<15)&GOOD[:,i]&GOOD[:,i+1]&(DIST[:,i]<=.02));y=[f(q) for q in rng.choice(zz,8)] if len(zz) else z
    rows.append((a//864e5,w[1],w[0]-i,np.mean([x[1] for x in z]),np.mean([x[0]-i for x in z]),np.mean([x[1] for x in y]),np.mean([x[0]-i for x in y])))
R=np.array(rows);d=np.unique(R[:,0]);by=[R[R[:,0]==x] for x in d]
def st(x):return 1e4*x[:,1].mean(),1e4*x[:,3].mean(),1e4*x[:,5].mean(),4e4*x[:,1].sum()/x[:,2].sum(),4e4*x[:,3].sum()/x[:,4].sum(),4e4*x[:,5].sum()/x[:,6].sum()
print('paired n',len(R),'bp equity per trip: wallet coin/random list/random liquid+gate',np.round(st(R)[:3],2),'bp per hour held',np.round(st(R)[3:],2),'hold h',np.round(R[:,[2,4,6]].mean(0)/4,1))
bs=np.array([st(np.concatenate([by[j] for j in rng.integers(0,len(by),len(by))])) for _ in range(2000)])
for n_,x in(('per trip wallet-random',bs[:,0]-bs[:,1]),('per trip wallet-liquid',bs[:,0]-bs[:,2]),('per hour wallet-random',bs[:,3]-bs[:,4]),('per hour wallet-liquid',bs[:,3]-bs[:,5])):print(n_,np.percentile(x,[2.5,50,97.5]).round(2))
