from vol import *
def ew(vv,span):
    a=2/(span+1);n=len(vv);w=a*(1-a)**np.arange(n-1,-1,-1.);w[0]=(1-a)**(n-1);return float((w*vv).sum())
def feat(c,t,span,nc=None):
    T,v=bars(c);k=np.searchsorted(T,(t//3600000)*3600000);nc=nc or math.ceil(span);return ew(v[max(0,k-nc):k],span)
if __name__=='__main__':
    y=np.array([(a+b)/2 for _,_,a,b in S]);out=[]
    for n in range(20,2400):
        f=np.array([feat(c,t,n) for t,c,_,_ in S]);A=np.c_[np.ones(len(y)),f]
        s=np.linalg.lstsq(A,y,rcond=None)[0];r=y-A@s; out.append((np.median(abs(r-np.median(r))),r.std(),n,s[0],s[1]))
    out.sort();print(*out[:8],sep='\n'); out.sort(key=lambda z:z[1]);print(*out[:5],sep='\n')
