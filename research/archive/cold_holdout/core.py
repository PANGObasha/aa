# frozen rule from sim/ (sim2.trade, sim3.base) on the held-out period, 15m and 1m, with optional funding
import sys,os,inspect,types,json
sys.path.insert(0,'/tmp/claude-0/s/215243093013/scratchpad/h2/sim');os.chdir('/tmp/claude-0/s/215243093013/scratchpad/h2')
import sim2;from sim3 import *
from base import OLD
S1=(OLD-T0)//M;PATH=[];DAY=96
src=inspect.getsource(sim2.trade)
for a,b in(('.527/cost','UC/cost'),('        peak=max(peak,cost)','        PATH.append((j,n,cost));peak=max(peak,cost)')):
    assert src.count(a)==1;src=src.replace(a,b)
def mk(**kw):
    g={**sim2.__dict__,'PATH':PATH,'UC':.527,**kw};exec(src,g);return g['trade']
t15=mk()
M1=(CUT-OLD)//60000;F1={x:np.full((len(cs),M1),np.nan) for x in 'ohlc'}
for k in ok:
    p=f'ok1/{cs[k]}.npy'
    if os.path.exists(p):
        a=np.load(p);j=((a[:,0]-OLD)//60000).astype(int);g=(j>=0)&(j<M1)
        for q,x in enumerate('ohlc'):F1[x][k,j[g]]=a[g,q+1]
Lh1=np.repeat(Lh[:,S1:],15,1);U41=np.repeat(U4[:,S1-1:-1],15,1)
ONE=dict(F=F1,Lh=Lh1,U4=U41);t1=mk(**ONE)
FR={}  # funding at 15m bar index -> rate
for k in ok:
    p=f'fund/{cs[k]}.json'
    FR[k]={int(round((t-T0)/M)):r for t,r in json.load(open(p))} if os.path.exists(p) else {}
def fund(k,one):
    """funding paid by the last trade() call, in equity shares: position carried over each funding time"""
    s=0.;f=FR[k];P={}
    for j,n,c in PATH:P[S1+j//15 if one else j]=n      # last size in each 15m bar
    e=max(P)
    for j,n in P.items():
        if j<e and j+1 in f:s+=n*F['c'][k][j]*f[j+1]
    return s
def go(pick,tr=t15,thr=0.,one=False,a=S1-1,b=N):
    """pick(i) -> coin or None. Trips: entry bar, exit bar, coin, net, peak, worst, adds, open, funding"""
    i=a;eq=pk=1.;dd=0;T=[]
    while i<b-1:
        k=pick(i)
        if k is None:i+=1;continue
        PATH.clear()
        if one:
            j,g,pc,w,ad,o=tr(k,(i+1-S1)*15,M1,thr);j=S1+j//15
        else:j,g,pc,w,ad,o=tr(k,i+1,b,thr)
        fu=fund(k,one);dd=min(dd,eq*(1+w)/pk-1);eq*=1+g;pk=max(pk,eq);T.append((i+1,j,k,g,pc,w,ad,o,fu,eq));i=j
    return T,eq-1,dd
def rule(i):
    k=base[i];return k if GOOD[k,i] and GOOD[k,i+1] and DIST[k,i]<=.0195 else None
MK_={m:mask(m) for m in('random in list','random, gate+volume')}
def rnd(mode,seed):
    rng=np.random.default_rng(seed);Q=MK_[mode]
    def p(i):
        m=np.flatnonzero(Q[:,i]&GOOD[:,i+1]);return rng.choice(m) if len(m) else None
    return p
day=lambda b:U(T0+b*M)
