from vol2 import *
lo=np.array([a for _,_,a,b in S]);hi=np.array([b for _,_,a,b in S]);y=(lo+hi)/2
def F(n): return np.array([feat(c,t,n,381) for t,c,_,_ in S])
def count(f,s,k,tol=2e-7):
    p=s+k*f;return (p>=lo-tol)&(p<=hi+tol)
best=[]
for n in np.arange(380.05,381.01,.05):
    f=F(n);keep=np.ones(len(y),bool)
    for _ in range(10):
        A=np.c_[np.ones(keep.sum()),f[keep]];s,k=np.linalg.lstsq(A,y[keep],rcond=None)[0];r=y-s-k*f;keep=abs(r)<5e-5
    b=max(((count(f,s+ds,k+dk).sum(),s+ds,k+dk) for ds in np.arange(-3e-5,3.01e-5,2e-6) for dk in np.arange(-1.5e-3,1.51e-3,5e-5)))
    best.append((b[0],round(n,2),b[1],b[2],s,k,r[keep].std()))
best.sort();print(len(y));print(*best,sep='\n')
n=best[-1][1];f=F(n);m=count(f,best[-1][2],best[-1][3])
for i in np.where(~m)[0]: print(ts(S[i][0]),S[i][1],lo[i],hi[i],best[-1][2]+best[-1][3]*f[i])
