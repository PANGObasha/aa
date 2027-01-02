from ex import *
B={}
def bars(c):
    if c not in B:
        r=json.load(open(f'hl1h/{c}.json')); B[c]=(np.array([b['t'] for b in r]),np.array([math.log(float(b['h'])/float(b['l'])) if float(b['l'])>0 else 0 for b in r]))
    return B[c]
def ema(v,n):
    a=2/(n+1);e=v[0]
    # bias-free enough: long history
    w=(1-a)**np.arange(len(v))[::-1]; return float((w*v).sum()/w.sum())
S=[]
for x in C:
    for v in variants(x):
        lo,hi,L=iv(x,.0871025,v)
        if lo<=hi+2e-9: S.append((x['t'],x['c'],lo,hi));break
if __name__=='__main__':
    y=np.array([(a+b)/2 for _,_,a,b in S])
    def feats(n,lag=0):
        o=[]
        for t,c,_,_ in S:
            T,v=bars(c);k=np.searchsorted(T,t,side='right')-1+lag; o.append(ema(v[max(0,k-2000):k],n))
        return np.array(o)
    for lag in (0,1):
      for n in (1,2,3,5,8,12,24,48,100,200,300,450,700,1000,1500,2000):
        f=feats(n,lag);A=np.c_[np.ones(len(y)),f];s,_,_,_=np.linalg.lstsq(A,y,rcond=None);r=y-A@s
        print(lag,n,s,'sd',r.std(),'max',abs(r).max())
