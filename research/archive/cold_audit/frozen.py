# a list frozen on the first day of each period: the N most traded coins of the 180 days before. One pass, N=40 named first, 25 and 60 as a check
import years;from years import *
import need
m=setup();years.m=m;b=load();x=np.full((3,)+m['c'].shape,np.nan)
for k,c in enumerate(m['coins']):a=b[c];x[:,k,((a[:,0]-m['t0'])//BAR).astype(int)]=a[:,[2,3,5]].T
del b;vol=np.nan_to_num(ema(x[2],per_bar(1440)))*(m['reach']>0);sp=np.nan_to_num(ema(np.log(x[0]/x[1]),per_bar(180)));del x
for Nn in(40,25,60):
    for y,(s,e) in spans().items():
        if y=='2026*':continue
        d=(m['t0']+s*BAR-need.D0)//need.DAY;tot=need.V[:,max(0,d-180):d].sum(1);names={need.cs[j] for j in np.argsort(-tot)[:Nn]}
        ok=np.array([c in names for c in m['coins']]);v=vol*ok[:,None];L=(np.argsort(np.argsort(-v,0,'stable'),0)<15)&(v>0);q={**m,'liquid':L,'best':np.where(L,sp,-1).argmax(0)}
        for n in('vault sizes, as claimed','cap126 cut 0bp','cap126 nocut 0bp','cap295 cut 0bp','cap1032 cut 0bp') if Nn==40 else('vault sizes, as claimed','cap126 cut 0bp'):
            T,g,dd=simulate(q,VAR[n],s,e);w=min(T,key=lambda t:t[5]);print(f"{Nn} {n:24}{y:12}{g:+.0%} dd {dd:.0%} n {len(T)} worst open {w[5]:+.0%} {m['coins'][w[2]]} {str(np.datetime64(m['t0']+w[0]*BAR,'ms'))[:10]}",flush=True)
