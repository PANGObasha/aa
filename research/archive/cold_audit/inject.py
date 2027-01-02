# replace the future of a held coin by a collapse; loss as share of account
from cmp import *
T,_,_=simulate(m,RULE,S0,N);rng=np.random.default_rng(3)
A={**RULE,'first':.02}
def path(c0,drop,bars,vol,rng):  # bars of 15m; log-linear fall with noise, then flat (trading stops)
    x=np.linspace(0,np.log(1-drop),bars+1)+np.r_[0,np.cumsum(rng.normal(0,vol,bars))] if vol else np.linspace(0,np.log(1-drop),bars+1)
    if vol:x-=np.linspace(0,x[-1]-np.log(1-drop),bars+1)
    c=c0*np.exp(x);o=c[:-1];c=c[1:];w=np.exp(abs(rng.normal(0,vol/2+1e-9,(2,bars))));return o,np.maximum(o,c)*w[0],np.minimum(o,c)/w[1],c
for cap in(126,295,1032):
  for cut in(True,False):
    row=[]
    for name,drop,bars,vol in(('90% in 1h',.9,4,0),('90% in 1 day, noisy',.9,96,.02),('99% in 4 days, noisy like LUNA',.99,384,.03)):
        L=[]
        for t in[T[i] for i in rng.choice(len(T)-50,150,replace=False)]:
            k,a=t[2],t[0];pre=np.array([m[x][k,a-600:a] for x in 'ohlc']);o,h,l,c=path(m['o'][k,a],drop,bars,vol,rng)
            full=np.concatenate([pre,[o,h,l,c]],1);q={n:full[i:i+1] for i,n in enumerate('ohlc')}
            hh=np.log(np.maximum.reduceat(full[1],np.arange(0,full.shape[1],4))/np.minimum.reduceat(full[2],np.arange(0,full.shape[1],4)))
            r0=m['reach'][k,a];e=[r0]
            for v in hh[150:]:e.append(e[-1]+2/451*(v-e[-1]))
            q['reach']=np.r_[np.full(600,r0),np.repeat(e[:-1],4)][None,:full.shape[1]];q['exit_ema']=ema(q['c'],per_bar(480))
            # keeps re-entering while the coin stays on top: repeat trips to the end of the fall
            eq=1.;i=600
            while i<full.shape[1]-1 and eq>0:
                u=trip(q,0,i,full.shape[1],{**A,'cap':cap/500,'cut':cut});eq*=1+u[3];i=u[1]+1
            L.append(eq-1)
        row.append(f'{name}: {np.median(L):+.0%} [{np.percentile(L,10):+.0%},{np.percentile(L,90):+.0%}]')
    print(cap,'cut' if cut else 'no cut',' | '.join(row),flush=True)
