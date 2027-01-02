import json,glob,os,numpy as np,trips
D={}
for p in glob.glob('hl/*_1m.json'):
    c=os.path.basename(p)[:-8];d=json.load(open(p))
    if not d: continue
    t=np.array([x['t'] for x in d]);t0=t[0];n=(t[-1]-t0)//60000+1
    a=np.full((n,4),np.nan);i=(t-t0)//60000
    a[i]=[[float(x['h']),float(x['l']),float(x['c']),float(x['v'])] for x in d]
    for k in range(1,n):   # missing minutes: flat candle at the last close, zero volume (standardize_gaps)
        if np.isnan(a[k,0]): a[k]=[a[k-1,2]]*3+[0]
    D[c]=(t0,np.log(a[:,0]/a[:,1]),a[:,3]*(a[:,0]+a[:,1]+a[:,2])/3,a[:,2])
def w(span):   # candlestick_manager._ema: bias-corrected, first value seeded with weight 1
    n=int(np.ceil(span));al=2/(span+1);x=al*(1-al)**np.arange(n-1,-1,-1);x[0]=(1-al)**(n-1);return x/x.sum()
W={}
def ema(c,k,t,span):   # k: 1 log range, 2 quote volume, 3 close; uses candles finished before t
    t0=D[c][0];e=t//60000-t0//60000   # candles [..e-1] finished
    if span not in W:W[span]=w(span)
    n=len(W[span]);s=D[c][k]
    if e-n<0 or e>len(s): return np.nan
    return float(W[span]@s[e-n:e])
if __name__=='__main__':
    lo=max(v[0] for v in D.values() if len(v[1])>4900);print(len(D),trips.T(lo))
    ent={r['coin'] for r in trips.load()}
    R=[r for r in trips.load() if r['t']>lo+300*60000]
    print(len(R))
    for r in R:
        v=sorted(D,key=lambda c:-np.nan_to_num(ema(c,2,r['t'],1000)) );rv={c:i+1 for i,c in enumerate(v)}
        out=[]
        for s in(60,120,180,240,300):
            l=sorted(D,key=lambda c:-np.nan_to_num(ema(c,1,r['t'],s)))
            k=l.index(r['coin']);out.append(f"{s}:"+','.join(f"{c}{'' if c in ent else '!'}({rv[c]})" for c in l[:k+1] if rv[c]<=60))
        print(r['coin'],trips.T(r['t']),'vr',rv[r['coin']],'|',' | '.join(out))
