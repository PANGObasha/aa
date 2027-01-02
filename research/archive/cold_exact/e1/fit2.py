from lad import *
import numpy as np
EPS=1e-9
def build(c,s,a,a0,bp,L,tk,st,n,T=1e18,inflate=False):
    """a0=s(1+v*vw); bp = s*w ; L = B*W_grid (usd). returns rungs (px,q)"""
    ps,pp=s,a;out=[]
    for _ in range(n):
        cost=ps*pp
        if cost>=L*.999: break
        px=math.floor(pp*(1-(a0+bp*cost/L))/tk+1e-9)*tk
        q=round(round(ps*1.33/st)*st,8)
        nc=cost+q*px
        ty=4
        if nc>L*1.01:
            q=round(round((L-cost)/(nc-cost)*q/st)*st,8);ty=5
        out.append((px,q,ty)); pp=(cost+q*px)/(ps+q);ps=round(ps+q,8)
        if ty==5:break
    return out
def a0_iv(c,s,a,bp,L,tk,os):
    """interval of a0 implied by observed prices, chaining on OBSERVED prices"""
    lo,hi=-9,9;ps,pp=s,a
    for r in os:
        cost=ps*pp; k=bp*cost/L
        h=1-r['px']/pp-k; l=1-(r['px']+tk)/pp-k
        lo=max(lo,l);hi=min(hi,h)
        pp=(cost+r['q']*r['px'])/(ps+r['q']);ps+=r['q']
    return lo,hi
C=[]
for x in g:
    os=sorted(x['o'],key=lambda r:-r['px']); c,s,a=x['k']
    if s==0 or len(os)<4 or os[-1]['ty']!='0005': continue
    if abs(os[0]['q']-1.33*s)>step(c): continue
    ps=s;ok=True
    for r in os[:-1]:
        if abs(r['q']-1.33*ps)>step(c)*.51: ok=False
        ps+=r['q']
    if not ok: continue
    tk=tick(os[len(os)//2]['px'],c); cost=s*a+sum(r['q']*r['px'] for r in os)
    dl=step(c)/2*os[-1]['px']
    C.append(dict(t=x['t0'],c=c,s=s,a=a,os=os,tk=tk,L=cost,dL=dl))
if __name__=='__main__':
    print(len(C))
    res=[]
    for bp in np.arange(.03,.13,.0005):
        ok=w=0
        for x in C:
            lo,hi=a0_iv(x['c'],x['s'],x['a'],bp,x['L'],x['tk'],x['os']); ok+=lo<=hi+1e-7
        res.append((ok,bp))
    print(sorted(res)[-12:])
    for x in C: print(ts(x['t']),x['c'],len(x['os']),'L=%.2f +- %.2f'%(x['L'],x['dL']))
