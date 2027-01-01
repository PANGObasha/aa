from timing import *
g=[];s=None
for i in range(S0,N):
    if flat[i] and s is None:s=i
    if not flat[i] and s is not None:g.append((i-s,s));s=None
g.sort(reverse=True);print('long flats h',[(round(a/4,1),U(T0+b*M)[:8]) for a,b in g[:12]],'flat bars in gaps>6h',sum(a for a,_ in g if a>24)/sum(a for a,_ in g))
