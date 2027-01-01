from state import *; from cnd import *; import itertools
O,h,_,_=build(); U=[o for o in O if o['ty']==9 and C(o['coin']) is not None]
lp={o['coin']:np.log(1) for o in U}
def ema(c,mn):
    z=C(c)[:,3].copy();a=2/(mn/15+1);e=np.empty(len(z));v=None
    for i,x in enumerate(z):
        if x==x: v=x if v is None else v+a*(x-v)
        e[i]=np.nan if v is None else v
    return e
G=[60,120,180,240,360,480,600,720,900,1080,1260,1440,1700,2000,2400,2900]
coins={o['coin'] for o in U}; EM={(c,g):ema(c,g) for c in coins for g in sorted({*G,*[round((a*b)**.5) for a in G for b in G]})}
print([ (d(o['t']),o['coin'],o['px']) for o in U])
res=[]
for a,b in itertools.combinations_with_replacement(G,2):
    m=round((a*b)**.5)
    rt=[]
    for o in U:
        j=(o['t']-S0)//BAR-1; rt.append(o['px']/max(EM[o['coin'],s][j] for s in(a,b,m)))
    rt=np.array(rt); res.append((np.median(abs(rt-np.median(rt))),rt.std(),a,b,np.median(rt)-1,rt.round(4)))
for r in sorted(res,key=lambda r:r[1])[:10]: print(r)
