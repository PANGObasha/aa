from ladder import *
ini={};P=[]
for o in seq:
    c=o['coin']
    if o['side']=='B' and o['psize']<1e-9:ini[c]=0.
    if o['side']=='B' and o['ty'] in(0,1):ini[c]=ini.get(c,0)+o['cost']
    if o['ty']==7 and o['pp'] and ini.get(c):P.append((.01059*o['psize']*o['pp']/ini[c],o['cost']/o['q']/o['pp']-1,o['q']/o['psize'],o['t']))
P=np.array(P)
for a,b in ((0,.012),(.012,.03),(.03,.07),(.07,.16),(.16,.35),(.35,1.2)):
    x=P[(P[:,0]>=a)&(P[:,0]<b)]
    if len(x):print(a,b,len(x),'tp%',(100*np.percentile(x[:,1],[5,25,50,75,95])).round(3),'qty frac',np.percentile(x[:,2],[5,50,95]).round(2))
for m in range(2,12):
    k=[i for i,t in enumerate(P[:,3]) if int(U(t)[:2])==m and P[i,0]<.012]
    print(m,len(k),(100*np.percentile(P[k,1],[10,50,90])).round(3))
