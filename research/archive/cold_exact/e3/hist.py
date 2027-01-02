# June to November from 1h candles: who should have led and was never bought
import numpy as np,sys,glob,os,json,mdl,trips,collections,fit2
iv=sys.argv[1];MS={'1h':3600000,'4h':14400000}[iv];T1=1794360000000+86400000
mdl_b=mdl.bars
def bars(c,i):
    p=f'hl/{c}_{i}.json'
    if not os.path.exists(p):return None
    d=json.load(open(p))
    if not d:return None
    return np.array([[x['t'],float(x['o']),float(x['h']),float(x['l']),float(x['c']),float(x['v']),x['n']] for x in d]),MS
mdl.bars=bars
k,s,s0=mdl.fit(iv,mdl.ent);print(iv,'model resid',round(s,2),'of',round(s0,2))
C=sorted({os.path.basename(p)[:-len(iv)-6] for p in glob.glob(f'hl/*_{iv}.json')});C=[c for c in C if bars(c,iv) is not None]
Z={c:mdl.est(c,iv,k) for c in C};t0=min(Z[c][0][0,0] for c in C);n=int((T1+30*86400000-t0)//MS);h=MS/3600000
LR=np.full((len(C),n),np.nan);V=LR.copy();P=LR.copy()
for j,c in enumerate(C):
    b,_,z=Z[c];i=((b[:,0]-t0)//MS).astype(int);g=(i>=0)&(i<n);i=i[g];LR[j,i]=z[g];V[j,i]=(b[:,5]*b[:,4])[g]/h;P[j,i]=b[g,4]
al=trips.load();F={}
for r in al:F.setdefault(r['coin'],[]).append(r)
R=[r for r in al if t0+2*86400000<r['t']<T1 and r['coin'] in C and (iv=='1h' or r['t']<float(sys.argv[2])*1000)]
def sc(t):   # last ~2h of volatility, interpolated inside the running bar; 6h volume
    e=(t-t0)/MS;i=int(e);f=e-i;w=2/h
    if iv=='1h': l=(f*LR[:,i]+LR[:,i-1]+(1-f)*LR[:,i-2])/2
    else: l=LR[:,i] if f>.5 else .5*LR[:,i]+.5*LR[:,i-1]
    return l,np.nanmean(V[:,i-int(max(1,6/h)):i+1],1)
ent=[j for j,c in enumerate(C) if c in F];B=np.zeros((len(C),len(R)),bool);rk=[]
for q,r in enumerate(R):
    l,v=sc(r['t']);y=C.index(r['coin']);v=np.nan_to_num(v);cut=np.sort(-v[ent])[23]
    B[:,q]=(np.nan_to_num(l)>1.5*l[y])&(v>=-cut)
    m=[j for j in ent if v[j]>=-cut and l[j]==l[j]];rk.append(sum(l[j]>l[y] for j in m))
t=np.array([r['t'] for r in R]);rk=np.array(rk);print(len(R),'trips',trips.T(t[0]),trips.T(t[-1]),'bought coin first %.2f, in first 3 %.2f'%((rk==0).mean(),(rk<3).mean()))
mon=sorted({trips.T(x)[:2] for x in t});print('picks a coin should have won by >50% (top 24 by volume), per month',mon)
for j in np.argsort(-B.sum(1))[:45]:
    c=C[j];x=[int((B[j]&np.array([trips.T(a)[:2]==m for a in t])).sum()) for m in mon]
    f=F.get(c);pre=int((B[j]&(t<f[0]['t'])).sum()) if f else 0
    print(c,'never' if not f else f"{len(f)} trips {trips.T(f[0]['t'])[:5]}-{trips.T(f[-1]['t'])[:5]}, missed before first trip {pre}, between {int((B[j]&(t>=f[0]['t'])&(t<=f[-1]['t'])).sum())}, after last {int((B[j]&(t>f[-1]['t'])).sum())}",x)
