# entry price vs lower EMA band: sharp upper edge identifies spans and dist. 1h closes, last partial close=entry px ignored
from vol import *
I=[(o['t'],o['coin'],o['lim'],o['taker'],(o['t']//H*H-C[o['coin']][0])//H-1) for o in seq if o['ty']==0 and o['coin'] in C and o['t']>C[o['coin']][0]+15*24*H]
print('n',len(I))
def emac(x,s):
    a=min(1,2/(s/60+1));o=x.copy()
    for i in range(1,len(x)):o[i]=o[i-1]*(1-a)+a*x[i]
    return o
S=[60,120,180,240,360,480,720,960,1200,1440,2000,2880,4320]
R={}
for s in S:
    E={c:emac(C[c][1][:,3],s) for c in C}
    R[s]=np.array([E[c][i] for _,c,_,_,i in I])
p=np.array([x[2] for x in I])
out=[]
for a in S:
    for b in S:
        if b<a:continue
        k=(a*b)**.5;km=min(S,key=lambda z:abs(np.log(z/k)))
        lo=np.minimum(np.minimum(R[a],R[b]),R[km]);d=p/lo-1
        q=np.percentile(d,[5,25,50,75,90,95,98])*100
        out.append((q[5]-q[2],a,b,q.round(2)))
for x in sorted(out,key=lambda x:x[0])[:12]:print(x[1],x[2],'pct5..98',x[3])
for x in out:
    if x[1]==x[2]:print('single',x[1],x[3])
