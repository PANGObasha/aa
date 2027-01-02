from vol2 import *
lo=np.array([a for _,_,a,b in S]);hi=np.array([b for _,_,a,b in S])
def F(n): return np.array([feat(c,t,n,381) for t,c,_,_ in S])
out=[]
for n in np.arange(380.02,381.001,.02):
    f=F(n)
    for s in (.01491,.014915,.01492,.014925,.01493):
        for vw in np.arange(34.3,34.81,.01):
            p=s*(1+vw*f); out.append((((p>=lo-2e-7)&(p<=hi+2e-7)).sum(),round(n,2),s,round(vw,2)))
out.sort(reverse=True)
for s in (.01491,.014915,.01492,.014925,.01493): print(s,[o for o in out if o[2]==s][:4])
for n in (380.02,380.5,381.0): print(n,[o for o in out if o[1]==n][:3])
for vw in (34.4,34.5,34.54,34.55,34.6): print(vw,[o for o in out if o[3]==vw][:3])
f=F(381.0)
for i in range(0,len(S)): 
    p=.01492*(1+34.54*f[i]); print(ts(S[i][0]),S[i][1],'%.7f %.7f pred %.7f diff %.1fe-6'%(lo[i],hi[i],p,1e6*(p-min(max(p,lo[i]),hi[i]))))
