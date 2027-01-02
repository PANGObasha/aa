# 36 neighbour settings x 1-year windows; also neighbours per calendar year
import years;from years import *
m=setup();years.m=m;SP=years.spans()
def choices():
    o={};v=ema(m['v_'],per_bar(1440)) if 'v_' in m else None
    b=load();cs=m['coins'];x=np.full((3,)+m['c'].shape,np.nan)
    for k,c in enumerate(cs):x[:,k,((b[c][:,0]-m['t0'])//BAR).astype(int)]=b[c][:,[2,3,5]].T
    age=np.cumsum(np.isfinite(m['c']),1);# first 20 days of data of the coin
    gap=np.isnan(m['reach'])
    vol=np.nan_to_num(ema(x[2],per_bar(1440)));lr=np.log(x[0]/x[1])
    start=np.zeros(m['c'].shape,bool)
    for k in range(len(cs)):
        j=np.flatnonzero(np.isfinite(m['c'][k]));seg=j[np.r_[True,np.diff(j)>96]]
        for s in seg:start[k,s:s+RULE['age_bars']-1]=True
    vol[start]=0;r=np.argsort(np.argsort(-vol,0,'stable'),0)
    L={t:(r<t)&(vol>0) for t in(10,15,20)}
    for s in(120,180,240,360):
        sp=np.nan_to_num(ema(lr,per_bar(s)))
        for t in L:o[s,t]=np.where(L[t],sp,-1).argmax(0)
    assert (o[180,15]==m['best']).mean()>.9999,(o[180,15]==m['best']).mean()
    return o,L
BL=None
def one(a):
    v,s,t,g,lo,hi=a;q=dict(m);q['best']=BL[0][s,t];q['liquid']=BL[1][t];q['limit']=m['limit']/1.0195*(1+g)
    T,gr,d=simulate(q,VAR[v],lo,hi);e=np.cumprod([1+x[3] for x in T]);b=np.r_[1,e[:-1]];low=min(b*(1+np.array([x[5] for x in T])))
    return a,gr,d,low-1
if __name__=='__main__':
    BL=choices();V=['cap126 cut 0bp','cap126 nocut 0bp','cap295 cut 0bp','cap295 nocut 0bp','cap1032 cut 0bp','cap1032 nocut 0bp']
    Y=96*365;last=m['c'].shape[1]-Y;st=list(range(idx('2022-01-01'),last+1,96*28))
    NB=[(s,t,g) for s in(120,180,240,360) for t in(10,15,20) for g in(.0175,.0195,.0225)]
    J=[(v,*n,a,a+Y) for v in V for n in NB for a in st]+[(v,*n,*SP[y]) for v in V for n in NB for y in SP]
    print(len(J),'runs',len(st),'windows',flush=True)
    with Pool(4) as p:R=p.map(one,J,16)
    pickle.dump(R,open('run3.pkl','wb'));n=len(V)*len(NB)*len(st)
    for v in V:
        a=np.array([(r[1],r[2],r[3]) for r in R[:n] if r[0][0]==v]);print(v,f"1y windows: growth med {np.median(a[:,0]):+.0%} 10/90 {np.percentile(a[:,0],10):+.0%}/{np.percentile(a[:,0],90):+.0%} | ends down {np.mean(a[:,0]<0):.0%} | touches -30/-50/-90% of start:",*[f"{np.mean(a[:,2]<=-x):.1%}" for x in(.3,.5,.9)],"| peak-to-low 30/50/90:",*[f"{np.mean(a[:,1]>=x):.1%}" for x in(.3,.5,.9)])
        for y in SP:
            z=np.array([(r[1],r[2],r[3]) for r in R[n:] if r[0][0]==v and r[0][4]==SP[y][0]and r[0][5]==SP[y][1]]);print('   ',y,f"36 neighbours growth med {np.median(z[:,0]):+.0%} [{z[:,0].min():+.0%},{z[:,0].max():+.0%}] dd med {np.median(z[:,1]):.0%} max {z[:,1].max():.0%} | dd>=30/50/90",*[f"{np.mean(z[:,1]>=x):.0%}" for x in(.3,.5,.9)])
