from em1 import *
import sys
from trail import O as OO
# time of last close before each order
lastsell=sorted(o['t1'] for o in OO.values() if o['side']=='A' and o['s1']<1e-9)
import bisect
z=np.load('em1.npz');R=z['R'];N=z['N'];I=json.load(open('em1I.json'))
rows=[];tag=[]
for r,i in zip(R,I):
    t,c,p,mk,oid=i[:5]
    if not mk: continue
    j=bisect.bisect_left(lastsell,t)-1;wait=(t-lastsell[j])/1e3
    if c not in M: M[c]=series(c)
    b,v,lo,hi=M[c];k=t//60000-b
    lowprev=v[k-6:k-1].min()
    if wait>300 and p<lowprev*(1-.0005): rows.append(r);tag.append((t,c,p,wait,p/lowprev-1,p/v[k-1]-1))
R=np.array(rows);print(len(R))
best=[]
for i in range(len(N)):
    for j in range(i,len(N)):
        ng=(N[i]*N[j])**.5;k=np.argmin(abs(np.log(N/ng)))
        r=np.maximum(np.maximum(R[:,i],R[:,j]),R[:,k])
        for d in np.arange(.012,.032,.0001):
            e=r-d; best.append((np.exp(-.5*(e/4e-4)**2).sum()-.7*(e>1.2e-3).sum(),int(N[i]),int(N[j]),round(d,4),int((abs(e)<8e-4).sum()),int((e>1.2e-3).sum())))
best.sort(reverse=True);print(*best[:25],sep='\n')
_,a,b_,d,_,_=best[0]
i,j=list(N).index(a),list(N).index(b_);k=np.argmin(abs(np.log(N/(a*b_)**.5)));r=np.maximum(np.maximum(R[:,i],R[:,j]),R[:,k])
import time
for q,tg in sorted(zip(r,tag),key=lambda x:x[0]): print('%.4f'%q,time.strftime('%m-%d %H:%M:%S',time.gmtime(tg[0]/1e3)),tg[1:4],'%.4f %.4f'%tg[4:])
