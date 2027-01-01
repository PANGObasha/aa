# standalone rule on OKX 15m, one slot, engineer 2's sizes/exits; coin rule vs random coin
from pick3 import *
from spac import HR,ema
import sys
A0,W0,B0=.0142,.0763,.555;TP0,TP1=.01352,.0071;CAP=1.14;INI=.0121;DD=1.33;MK,TK,SL=1e-4,2.5e-4,2e-4
ok=[k for k,c in enumerate(cs) if has[c]];F={}
for nm,j in(('o',1),('h',2),('l',3),('c',4)):
    X=np.full((len(cs),N),np.nan)
    for k in ok:a=K[cs[k]];X[k,((a[:,0]-T0)//M).astype(int)]=a[:,j]
    F[nm]=X
Lh=np.full((len(cs),N),np.nan);U4=Lh.copy();hb=(T0+np.arange(N)*M)//H
for k in ok:
    u,v=HR[cs[k]];e=ema(v,450);j=np.searchsorted(u,hb)-1;g=j>=0;Lh[k,g]=e[j[g]]
    U4[k]=last(K[cs[k]][:,0],emas(K[cs[k]][:,4],480),M)
X240=LR(240);V1=VO(1440);DIST=cl/LOW()-1
def trade(k,i,end,thr=0.):
    """One trip from bar i's open, in shares of equity. Adds are checked before exits, never both in a bar."""
    o,h,l,c=(F[x][k] for x in 'ohlc');p=o[i]*(1+SL);n=INI/p;cost=INI;pnl=-INI*TK;worst=0.;adds=0;peak=cost;j=i;cut=0
    while True:
        add=False
        while cost<CAP*.999:
            a=cost/n;b=min(a*(1-(A0+W0*cost+B0*Lh[k,j])),o[j])
            if not l[j]<b*(1-thr):break
            q=DD*n
            if cost+q*b>CAP*1.01:q=(CAP-cost)/b
            n+=q;cost+=q*b;pnl-=q*b*MK;adds+=1;add=True
        peak=max(peak,cost);worst=min(worst,pnl+n*l[j]-cost)
        if j>i and not add:
            s=cost/n*(1+TP0-TP1*cost)
            if h[j]>s*(1+thr):
                s=max(s,o[j]);return j,pnl+n*s*(1-MK)-cost,peak,worst,adds,False
            if cost>.9*CAP and c[j]>=U4[k,j]*1.02:          # unstuck: taker at the close
                f=min(.527/cost,1);x=n*f*c[j]*(1-TK-SL);pnl+=x-cost*f;cost*=1-f;n*=1-f;cut+=1
        if j+1>=end or not np.isfinite(c[j+1]):return j,pnl+n*c[j]*(1-TK-SL)-cost,peak,worst,adds,True
        j+=1
VR=np.full((len(cs),N),99);VR[ok]=np.argsort(np.argsort(-nz(V1[ok]),0),0);GOOD=np.isfinite(F['c'])&np.isfinite(Lh)&np.isfinite(U4)
def mask(mode):
    if mode=='rule':return GOOD&(VR<18)&(DIST<=.02)
    if mode=='rule, no gate':return GOOD&(VR<18)
    if mode=='rule, no volume cut':return GOOD&(DIST<=.02)
    if mode=='random in list':return GOOD
    if mode=='random, gate':return GOOD&(DIST<=.02)
    if mode=='random, gate+volume':return GOOD&(VR<18)&(DIST<=.02)
    if mode=='calmest, gate+volume':return GOOD&(VR<18)&(DIST<=.02)
def run(mode,a,b,rng=None,thr=0.):
    Q=MASK.setdefault(mode,mask(mode));i=a;eq=pk=1.;dd=0;T=[]
    while i<b-1:
        m=Q[:,i]&GOOD[:,i+1]
        if not m.any():i+=1;continue
        if rng is not None:k=rng.choice(np.flatnonzero(m))
        elif mode[:4]=='calm':k=np.where(m,X240[:,i],9).argmin()
        else:k=np.where(m,X240[:,i],-1).argmax()
        j,g,pkc,w,ad,op=trade(k,i+1,b,thr);dd=min(dd,eq*(1+w)/pk-1);eq*=1+g;pk=max(pk,eq);T.append((i+1,j,k,g,pkc,w,ad,op));i=j
    return T,eq-1,dd
MASK={}
def line(name,R):
    G=[r[1] for r in R];D_=[r[2] for r in R];T=[x for r in R for x in r[0]];g=np.array([x[3] for x in T]);c=np.array([x[4] for x in T])
    print(f"{name:24} runs={len(R):3} trades/run={len(T)/len(R):.0f} win={np.mean(g>0):.1%} net/trade={1e4*g.mean():.2f}bp of equity, {1e4*g.sum()/c.sum():.0f}bp of peak cost | growth med={np.median(G):+.0%} [{np.percentile(G,10):+.0%},{np.percentile(G,90):+.0%}] dd med={np.median(D_):.0%} worst={min(D_):.0%} full-ladder={np.mean(c>1):.2%}",flush=True)
S0=18*96;MID=(SP-T0)//M
if __name__=='__main__':
    for nm,a,b in(('ALL 2 Feb-1 Nov',S0,N),('Feb-Jun',S0,MID),('Jul-Nov 1',MID,N)):
        print('==',nm)
        for m in('rule','rule, no gate','rule, no volume cut','calmest, gate+volume'):line(m,[run(m,a+d,b) for d in range(0,200,10)])
        for m in('random in list','random, gate','random, gate+volume'):line(m,[run(m,a+d,b,np.random.default_rng(d)) for d in range(0,200,5)])
    line('rule, 5bp through',[run('rule',S0+d,N,thr=5e-4) for d in range(0,200,10)]);line('random list, 5bp thr',[run('random in list',S0+d,N,np.random.default_rng(d),5e-4) for d in range(0,200,5)])
