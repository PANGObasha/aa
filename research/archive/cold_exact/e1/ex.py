from fit2 import *
import itertools
def r10(x): 
    m=10.0**10; y=x*m; return (math.floor(y+0.5) if y>=0 else -math.floor(-y+.5))/m
def round_dn(n,s): return r10(math.floor(n/s)*s)
def round_n(n,s): return r10(math.floor(n/s+.5)*s)
def dyn_dn(n,d=5):
    sh=d-math.floor(math.log10(abs(n)))-1; m=10.0**sh
    return r10(math.floor(n*m)/m)
def hl_buy(px,tk): return round_n(dyn_dn(round(px,6)),tk)
def true_px(px,tk):
    return [y for y in (round_n(px+k*tk,tk) for k in (0,1)) if abs(hl_buy(y,tk)-px)<tk*1e-3]
def variants(x):
    tk=x['tk']; return [v for v in itertools.product(*[true_px(r['px'],tk) for r in x['os']])]
def iv(x,bp,v,L=None):
    lo,hi=-9,9;ps,pp=x['s'],x['a'];costs=[]
    L=L or x['s']*x['a']+sum(r['q']*p for r,p in zip(x['os'],v))
    for r,p in zip(x['os'],v):
        cost=ps*pp;k=bp*cost/L
        hi=min(hi,1-p/pp-k);lo=max(lo,1-(p+x['tk'])/pp-k)
        pp=pp*(ps/(ps+r['q']))+p*(r['q']/(ps+r['q']));ps+=r['q']
    return lo,hi,L
if __name__=='__main__':
    V=[(x,variants(x)) for x in C]
    print([len(v) for x,v in V])
    best=[]
    for bp in np.arange(.085,.0890,.00002):
        best.append((sum(any((lambda z:z[0]<=z[1]+2e-9)(iv(x,bp,v)) for v in vs) for x,vs in V),round(bp,6)))
    best.sort();print(best[-30:])
