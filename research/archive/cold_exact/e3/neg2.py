import numpy as np,trips,fit2,collections
from s119 import G,A0,R,y,t,ent,al
allc=sorted(G);ix=[allc.index(c) for c in ent];yy=np.array([allc.index(r['coin']) for r in R])
V,L,E=fit2.prep(G,A0,R,allc,119,119);V=np.nan_to_num(V);L=np.nan_to_num(L);j=np.arange(len(R))
cut=-np.sort(-V[:,ix],1)[:,23][:,None]
beat=(L>1.15*L[j,yy][:,None])&(V>=cut)
F={}
for r in al:F.setdefault(r['coin'],[]).append(r['t'])
M=1795650000000 # 26 Nov 00:00
print('coin: picks it should have won (>15% higher, inside top-24 volume), before / after 26 Nov; his entries before / after; first entry')
for i in np.argsort(-beat.sum(0)):
    c=allc[i];b=beat[:,i]
    if b.sum()<2 and c in F:continue
    if not b.sum():break
    f=[x for x in F.get(c,[]) if x>A0];print(f"{c}{'' if c in F else '*'} {(b&(t<M)).sum()}/{(b&(t>=M)).sum()} ready {(b&(E[:,i]<.002)).sum()}; {sum(x<M for x in f)}/{sum(x>=M for x in f)} {trips.T(F[c][0])[:11] if c in F else 'never'} | {[trips.T(x)[:5] for x in t[b][:1]]}-{[trips.T(x)[:5] for x in t[b][-1:]]}")
p=fit2.score(V[:,ix],L[:,ix],E[:,ix],y,24,(0,0,1))
import sys
print('top1',p[t<M].mean(),p[t>=M].mean())
for a,b in((0,M),(M,9e15)):
    g=(t>=a)&(t<b);s=fit2.score(V[g][:,ix],L[g][:,ix],E[g][:,ix],None,24,(0,0,1),ret=True).argmax(1)
    mi=[(ent[k],ent[q]) for k,q in zip(s,y[g]) if k!=q];print('wrong leaders',collections.Counter(x[0] for x in mi).most_common(8),'bought instead',collections.Counter(x[1] for x in mi).most_common(8))
