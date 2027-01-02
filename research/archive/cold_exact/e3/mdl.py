# estimate mean 1m log range inside a 5m/15m HL candle from its range, body and trade count
import json,os,numpy as np,trips
from r1m import D
ent=sorted({r['coin'] for r in trips.load()})
def bars(c,iv):
    p=f'hl/{c}_{iv}.json'
    if not os.path.exists(p): return None
    d=json.load(open(p));ms={'5m':300000,'15m':900000,'1h':3600000}[iv]
    return np.array([[x['t'],float(x['o']),float(x['h']),float(x['l']),float(x['c']),float(x['v']),x['n']] for x in d]),ms
def X(b,ms):
    m=ms/60000;lr=np.log(b[:,2]/b[:,3]);body=np.abs(np.log(b[:,4]/b[:,1]));n=b[:,6]/m
    L=np.log(lr+1e-6);N=np.log(n+.05)
    return np.c_[np.ones(len(b)),L,N,N**2,N**3,L*N,np.log((body+1e-6)/(lr+1e-6)+.05),L**2]
def fit(iv,cs):
    A=[];y=[]
    for c in cs:
        q=bars(c,iv)
        if q is None or c not in D: continue
        b,ms=q;m=ms//60000;t0=D[c][0];i=((b[:,0]-t0)//60000).astype(int);ok=(i>=0)&(i+m<=len(D[c][1]))
        b=b[ok];i=i[ok];z=np.array([D[c][1][j:j+m].mean() for j in i]);g=(z>0)&(b[:,2]>b[:,3])
        A.append(X(b[g],ms));y.append(np.log(z[g]))
    A=np.vstack(A);y=np.hstack(y);k=np.linalg.lstsq(A,y,rcond=None)[0];return k,(y-A@k).std(),y.std()
def est(c,iv,k):
    b,ms=bars(c,iv);z=np.exp(np.clip(X(b,ms)@k,-20,0));z[b[:,2]<=b[:,3]]=0;return b,ms,z
if __name__=='__main__':
    for iv in('5m','15m'):
        k,s,s0=fit(iv,ent);print(iv,'resid sd',round(s,3),'of',round(s0,3),k.round(3))
        out=[]
        for c in ent:
            if c not in D or bars(c,iv) is None: continue
            b,ms,z=est(c,iv,k);m=ms//60000;t0=D[c][0]
            q=[]
            for j in range(len(b)-int(180/m)):
                i=int((b[j,0]-t0)//60000)
                if i<0 or i+180>len(D[c][1]): continue
                q.append((z[j:j+180//m].mean(),D[c][1][i:i+180].mean()))
            if len(q)<20: continue
            q=np.array(q);g=(q>0).all(1);r=np.log(q[g,0]/q[g,1]);out.append((c,round(float(np.exp(np.median(r))),2),round(float(r.std()),3)))
        print(out)
