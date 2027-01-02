from vol2 import *
def sig(x,n): return round(x,n-1-math.floor(math.log10(x)))
modes={'raw':lambda a,c:a,'dec':lambda a,c:round(a,6-META[c]['szDecimals']),'sig6':lambda a,c:sig(a,6),'sig5':lambda a,c:sig(a,5)}
def prep(mode):
    P=[]
    for x in C:
        y=dict(x);y['a']=modes[mode](x['a'],x['c']);P.append((y,variants(y)))
    return P
def score(P,n,s,vw,w,tol=2e-9,show=False):
    k=0;bad=[]
    for x,vs in P:
        a0=s*(1+vw*feat(x['c'],x['t'],n,math.ceil(n)))
        ok=any((lambda z:z[0]-tol<=a0<=z[1]+tol)(iv(x,s*w,v)) for v in vs);k+=ok
        if not ok: bad.append((ts(x['t']),x['c'],[tuple((z*1e6).round(2) if 0 else round((a0-z)*1e6,2) for z in iv(x,s*w,v)[:2]) for v in vs][:2]))
    return (k,bad) if show else k
if __name__=='__main__':
    for m in modes:
        P=prep(m)
        print(m,sorted(((score(P,n,.01492,vw,5.838),n,vw) for n in (380.1,380.2,380.3,380.4,380.5,380.6,380.7,380.8,380.9,381) for vw in (34.53,34.54,34.55,34.56)),reverse=True)[:6])
