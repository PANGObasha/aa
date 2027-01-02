from em1 import *
import bisect,time,sys
from trail import O as OO
lastsell=sorted(o['t1'] for o in OO.values() if o['side']=='A' and o['s1']<1e-9)
I=json.load(open('em1I.json'))
# exact HL 1m when available
def ser(c,t):
    if os.path.exists(f'hl1m/{c}.json'):
        b,v,src=hl(c);k=t//60000-b
        if src[max(0,k-540):k].max()==1: return b,v,1
    b,v,lo,hi=series(c) if c not in M else M[c];M[c]=(b,v,lo,hi);return b,v,0
X=[]
for i in I:
    t,c,p,mk,oid=i[:5]
    j=bisect.bisect_left(lastsell,t)-1;wait=(t-lastsell[j])/1e3
    if not mk or wait<200: continue
    b,v,ex=ser(c,t);k=t//60000-b
    if p<v[k-6:k-1].min()*(1-.0004): X.append((t,c,p,ex,v[:k],wait))
spans=np.arange(150,640,3.)
def ema(v,n):
    nc=math.ceil(n);a=2/(n+1);w=a*(1-a)**np.arange(nc-1,-1,-1.);w[0]=(1-a)**(nc-1);return float(w@v[-nc:])
fine=np.arange(150,640)
E_=np.array([[np.log(x[2]/ema(x[4],n)) for n in fine] for x in X])
if __name__=='__main__':
    print(len(X))
    for sig in (1e-4,2e-4):
        out=[]
        for i in range(0,340,4):
            for j in range(i+20,490,4):
                k=int(round((fine[i]*fine[j])**.5))-150
                r=np.maximum(np.maximum(E_[:,i],E_[:,j]),E_[:,k])
                for d in np.arange(.016,.028,sig/2):
                    e=r-d;out.append((np.exp(-.5*(e/sig)**2).sum()-.5*(e>8e-4).sum(),int(fine[i]),int(fine[j]),round(d,5),int((abs(e)<2*sig).sum()),int((e>8e-4).sum())))
        out.sort(reverse=True);print(sig,*out[:14],sep='\n')
