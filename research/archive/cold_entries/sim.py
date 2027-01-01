# the rules on their own on OKX 15m: one coin at a time. No look at the wallet's trades.
from pick import grid,ew,cs,K,T0,N,M,np,sys,U,CUT,emas
from spac import HR,ema
H=3600000
A0,W0,B0=.0143,.0871,.5397   # spacing = A0 + W0*r + B0*L
R0=.01059;DD=1.33;WEL=1.1397 # first order as a share of the cap; add = 1.33 x position; cap as a multiple of equity
TP0,TP1=.01348,.00781;MK,TK,SL=1e-4,2.5e-4,2e-4
def arrays(s1=30,s2=360,lr=480,vs=720,volspan=432):
    o={k:grid(lambda a,j=j:a[:,j]) for k,j in (('o',1),('h',2),('l',3),('c',4))}
    o['LR']=np.nan_to_num(grid(lambda a:ew(np.log(a[:,2]/a[:,3]),lr)),nan=-1);o['V']=np.nan_to_num(grid(lambda a:ew(a[:,7],vs)),nan=-1)
    s3=round((s1*s2)**.5);o['low']=grid(lambda a:np.minimum(np.minimum(emas(a[:,4],s1),emas(a[:,4],s2)),emas(a[:,4],s3)))
    L=np.full((len(cs),N),np.nan)  # volatility known at the start of bar i: completed hours only
    hb=(T0//M+np.arange(N))*M//H
    for k,c in enumerate(cs):
        e=ema(HR[c][1],volspan);j=hb-HR[c][0][0]-1;ok=(j>=0)&(j<len(e));L[k,ok]=e[j[ok]]
    o['L']=L;return o
def choose(D,keep=12):
    vr=np.argsort(np.argsort(-D['V'],0),0);Y=np.where(vr<keep,D['LR'],-1);return Y.argmax(0)
def trade(D,k,i,end,fixed=None,px=None):
    """open at bar i's open; returns (exit bar, pnl, cost peak r, fees in, worst open loss) in units of the cap"""
    p=D['o'][k,i]*(1+SL);n=R0/p;cost=R0;fee=R0*TK;turn=R0;worst=0;fills=0
    j=i
    while True:
        r=cost;a=cost/n
        added=False
        while r<.999:                      # adds first, then take-profit only on a later bar
            d=fixed if fixed else A0+W0*r+B0*D['L'][k,j]
            b=min(a*(1-d),D['o'][k,j] if j>i else 9e99)
            if not D['l'][k,j]<b:break
            q=DD*n
            if cost+q*b>1.01:q=(1-cost)/b
            n+=q;cost+=q*b;fee+=q*b*MK;turn+=q*b;a=cost/n;r=cost;added=True;fills+=1
        worst=min(worst,n*D['l'][k,j]-cost)
        if j>i and not added:
            s=a*(1+TP0-TP1*r)
            if D['h'][k,j]>s:
                s=max(s,D['o'][k,j]);return j,n*s*(1-MK)-cost-fee,r,worst,turn,fills,False
        j+=1
        if j>=end or np.isnan(D['c'][k,j]):
            j-=1;return j,n*D['c'][k,j]*(1-TK-SL)-cost-fee,r,worst,turn,fills,True
def run(D,top,gate=.0175,a=1400,b=None,fixed=None,rng=None):
    b=b or N;i=a;eq=1.;pk=1.;dd=0;T=[]
    while i<b-1:
        k=top[i] if rng is None else rng.choice(np.argsort(-D['V'][:,i])[:12])
        if np.isfinite(D['o'][k,i+1]) and np.isfinite(D['L'][k,i+1]) and (D['c'][k,i]<=D['low'][k,i]*(1+gate)):
            j,g,r,w,tu,f,op=trade(D,k,i+1,b,fixed)
            dd=min(dd,eq*(1+WEL*w)/pk-1);eq*=1+WEL*g;pk=max(pk,eq);T.append((i+1,j,k,g,r,w,tu,f,op));i=j
        else:i+=1
    return T,eq,dd
def show(name,T,eq,dd):
    g=np.array([t[3] for t in T]);r=np.array([t[4] for t in T])
    print(f"{name}: n={len(T)} win={np.mean(g>0):.1%} net/peak-cost bps={1e4*g.sum()/r.sum():.1f} median bps={1e4*np.median(g/r):.1f} net/trade % equity={100*WEL*g.mean():.4f} equity x{eq:.3f} maxDD={dd:.1%} adds={np.mean([t[7]>0 for t in T]):.0%} hold med h={np.median([t[1]-t[0]+1 for t in T])/4:.1f} max h={max(t[1]-t[0] for t in T)/4:.0f} open at end={T[-1][8]} openpnl={100*WEL*T[-1][3] if T[-1][8] else 0:.1f}%")
# self check: one rung, hand computed
