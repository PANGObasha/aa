# bot rhythm from recent orders (mechanics); k*ATR alternative for spacing
from spac import *
import subprocess
last={}
for o in orders:
    d=last.setdefault(o['order']['oid'],dict(o['order'],ev={}));d['ev'][o['status']]=o['statusTimestamp']
L=list(last.values())
for k in (0,1,4,5,7):
    v=[(d['ev']['canceled']-d['timestamp'])/6e4 for d in L if typ(d)==k and 'canceled' in d['ev']]
    if v:print('type',k,'cancelled',len(v),'life min',np.percentile(v,[5,25,50,75,95]).round(1))
v=np.array([d['ev']['canceled']%3600000/6e4 for d in L if typ(d) in(4,5,6) and 'canceled' in d['ev']]);print('grid cancels within 6 min of the hour',(v<6).mean().round(2))
open_=sorted([(d['timestamp'],d['ev'].get('canceled',d['ev'].get('filled',9e18)),d['coin']) for d in L if typ(d) in(4,5,6)])
SP=1782864000000
rows=[]
for t,c,i,r,d in P:
    a=K[c];j=int((t-a[0,0])//M)-1
    if j<60:continue
    rows.append((t,r,d,*[np.mean(np.maximum(a[j-n+1:j+1,2],a[j-n:j,4])-np.minimum(a[j-n+1:j+1,3],a[j-n:j,4]))/a[j,4] for n in(14,56)]))
X=np.array(rows);tr=X[:,0]<SP;d=X[:,2]-.0871*X[:,1]
for c,nm in ((3,'ATR 3.5h'),(4,'ATR 14h')):
    k=np.median(d[tr]/X[tr,c]);e=abs(d-k*X[:,c])*1e4;print('spacing = k x',nm,'k',k.round(2),'fit med err',np.median(e[tr]).round(1),'confirm',np.median(e[~tr]).round(1),'multiple range',np.percentile(X[:,2]/X[:,c],[5,50,95]).round(1))
