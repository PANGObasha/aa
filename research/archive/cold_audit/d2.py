# collapses in the daily candles of surviving coins, while they were in the top 15 by yesterday's volume
from need import *
L=np.full_like(P,np.nan)
for k,c in enumerate(cs):
    a=np.array(json.load(open(f'd/{c}.json')))
    if len(a):L[k,((a[:,0]-D0)//DAY).astype(int)]=a[:,3]
R=[]
for d in range(184,ND-1):
    for k in np.flatnonzero((rank[:,d]<15)&(V[:,d]>0)):
        q=np.nanmin(L[k,d+1:d+4])/P[k,d]-1 if np.isfinite(L[k,d+1:d+4]).any() else 0
        if q<-.45:R.append((mon[d],cs[k],round(q,2)))
seen={}
for m_,c,q in R:seen[(m_,c)]=min(q,seen.get((m_,c),0))
print('falls >45% within 3 days from a top-15 close, survivors only',len(seen));print(sorted(seen.items()))
print('coins with candles by year start',{y:int((V[:,np.flatnonzero(mon==f'{y}-01')[0]]>0).sum()) for y in range(2022,2027)})
