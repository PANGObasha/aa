import years,os;from years import *
m=setup();years.m=m;V={f[:-5] for f in os.listdir('/home/user/aa/research/data/okx_15m_wide')}
ix=[k for k,c in enumerate(m['coins']) if c in V];b=load();x=np.full((3,len(ix),m['c'].shape[1]),np.nan)
for n,k in enumerate(ix):a=b[m['coins'][k]];x[:,n,((a[:,0]-m['t0'])//BAR).astype(int)]=a[:,[2,3,5]].T
q={k:(v[ix] if getattr(v,'ndim',0)==2 else v) for k,v in m.items()};q['coins']=[m['coins'][k] for k in ix];del b
old=q['reach']>0  # enough history
vol=np.nan_to_num(ema(x[2],per_bar(1440)))*old;sp=np.nan_to_num(ema(np.log(x[0]/x[1]),per_bar(180)));L=(np.argsort(np.argsort(-vol,0,'stable'),0)<15)&(vol>0);q['liquid']=L;q['best']=np.where(L,sp,-1).argmax(0)
print(len(ix),'list coins with data by year',[int((np.isfinite(q['c'][:,s:e]).any(1)).sum()) for s,e in spans().values()])
for n in('vault sizes, as claimed','cap126 cut 0bp','cap126 nocut 0bp','cap295 cut 0bp','cap1032 cut 0bp'):
    for y,(s,e) in spans().items():
        T,g,d=simulate(q,VAR[n],s,e);w=min(T,key=lambda t:t[5]);print(f"{n:24}{y:12}{g:+.0%} dd {d:.0%} n {len(T)} worst open {w[5]:+.0%} {q['coins'][w[2]]} {str(np.datetime64(m['t0']+w[0]*BAR,'ms'))[:10]}")
