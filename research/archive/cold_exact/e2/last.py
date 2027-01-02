import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from n2 import *
# joint fit using L/2 while two coins were held; L from 1.20 to 1.30
two=np.array([ (d[i]!=0)&(d2[i]==0) for i in range(len(X))])
def c(s,e,L,idx): return sum(abs(close_px(AF[i],w[i],tt[i],s,e,L/2 if two[i] else L)-p[i])<tt[i]/10 for i in idx)
tt=[float('%.10g'%x) for x in t]
allx=range(len(X)); H2=[i for i in allx if X[i][4]>=1796083200000]
print('best',c(.01346,.00463,1.248,allx),len(X),'Dec+',c(.01346,.00463,1.248,H2),len(H2))
print('e at L=1.248',[(round(e,6),c(.01346,e,1.248,allx)) for e in np.arange(.00459,.00468,.00001)])
print('L',[(L,max((c(.01346,round(e,5),L,allx),round(e,5)) for e in np.arange(.00455,.00475,.00001))) for L in (1.24,1.244,1.246,1.248,1.25,1.252,1.256)])
# equity drawdown incl. unrealised, XMR Dec: lowest 15m low while held
R=json.load(open('hl/XMR_15m_11-11.json'));worst=0
for r in R:
    t0=r['t']
    o=[x for x in O if x['coin']=='XMR' and x['t']<=t0+900000]
    if not ('12-04 17'<=T(t0)[:8]<='12-06 14'): continue
    o=o[-1]; ps=o['pos']+(o['q'] if o['side']=='B' else -o['q']); a=(o['pos']*o['avg']+o['n'])/ps if o['side']=='B' else o['avg']
    b=H[bisect.bisect([h[0] for h in H],t0+900000)-1][1]
    eq=b+ps*(float(r['l'])-a); dd_=1-eq/277569
    if dd_>worst: worst=dd_;wt_=(T(t0),r['l'],round(ps,1),round(b),round(eq))
print('XMR equity drawdown %.3f'%worst,wt_)
