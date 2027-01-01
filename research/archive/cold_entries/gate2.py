# sharper gate search: 15m OKX where present, EMA carried to the entry minute with a linear path from last close to entry price
from ladder import *
import os,sys
W='/home/user/aa/research/data/okx_15m_wide/';M=900000
K={}
for fn in sorted(os.listdir(W)):
    try:r=json.load(open(W+fn))
    except Exception:continue
    a=np.array([[float(z) for z in x[:8]] for x in r]);a=a[a[:,0]<CUT];K[fn[:-5]]=a
def emas(x,span,bar=15):
    a=2/(span+1);b=1-(1-a)**bar;o=np.empty(len(x));e=x[0]
    for i,v in enumerate(x):
        p=x[i-1] if i else v
        e=e*(1-a)**bar+(1-(1-a)**bar)*(p+v)/2 if span<60 else e*(1-b)+b*(v+(p-v)*.5) # midpoint of bar path
        o[i]=e
    return o
def carry(E,c,i,mins,px,span):
    a=2/(span+1);k=(1-a)**mins
    return E[i]*k+(1-k)*(c[i]+px)/2
if __name__=='__main__':
    I=[]
    scale={}
    for o in seq:
        if o['ty']==0 and o['coin'] in K:
            A=K[o['coin']];i=int((o['t']-A[0,0])//M)-1
            if 600<=i<len(A):I.append((o['coin'],i,(o['t']%M)/6e4,o['lim'],o['taker']>0,o['t']))
    print('coins',len(K),'n',len(I));S=[30,60,90,120,180,240,300,360,420,480,600,720,960,1440]
    fine=sorted(set(S)|{round((a*b)**.5) for a in S for b in S})
    Q={}
    for s in fine:
        E={c:emas(K[c][:,4],s) for c in K};Q[s]=np.array([carry(E[c],K[c][:,4],i,m,p,s) for c,i,m,p,_,_ in I])
    p=np.array([x[3] for x in I]);tk=np.array([x[4] for x in I]);out=[]
    for a in S:
        for b in S:
            if b>=a:
                d=(p/np.minimum(np.minimum(Q[a],Q[b]),Q[round((a*b)**.5)])-1)*1e4
                h=np.histogram(d[~tk],np.arange(-400,600,10))[0];q=np.percentile(d,[50,75,90,95,98,99.5])
                out.append((h.max()/ (~tk).sum(),-400+10*h.argmax(),a,b,q.round()))
    for x in sorted(out,key=lambda x:-x[0])[:12]:print(*x)
    print('tightest top');
    for x in sorted(out,key=lambda x:x[4][4]-x[4][1])[:8]:print(*x)
