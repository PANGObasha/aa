from em3 import *
import em2
em2.load=load2
res=[]
for s0 in list(range(5,100,20))+list(range(100,420,15)):
    for s1 in range(max(s0,300),451,10):
        e=ev2(s0,s1); cut=min(x[1] for x in e); bf=max(x[2] for x in e); res.append((bf-cut,s0,s1,cut,bf))
res.sort()
print(len(res)); 
for r in res[:22]: print('gap %.4f spans %d %d min cut %.4f max before %.4f'%r)
k=[r for r in res if r[0]<=.0003]; print('fit set gap<=3bp',len(k),'s0',min(r[1] for r in k),max(r[1] for r in k),'s1',min(r[2] for r in k),max(r[2] for r in k),'dist',min(min(r[3:]) for r in k),max(max(r[3:]) for r in k))
# no-cut spells at lower exposure: did the condition hold?
s0,s1=res[0][1:3]
ALL={}
print('spells with we .6-1.25 without a cut: highest close/U-1 and minutes above 2.15%')
def series(c,t):
    if c in('ONDO','XMR'): R=HL[c]
    else: R,_=cand(c,t)
    if not R or R[-1][0]<t: return None
    k=(c,R[0][0],'x')
    if k not in Z: Z[k]=(np.array([r[0] for r in R]),np.array(R),{})
    return Z[k]
done=[]
for s in S:
    for i,o in enumerate(s):
        if o['we2']<.5 or i+1>=len(s): continue
        n=s[i+1]
        if o['coin']=='IP' : continue
        z=series(o['coin'],o['t'])
        if z is None: continue
        U=np.maximum(np.maximum(val(z,s0),val(z,s1)),val(z,(s0*s1)**.5))
        a=np.searchsorted(z[0],o['t2'],'right');b=np.searchsorted(z[0],n['t'],'right')-1
        if b-a<2: continue
        x=z[1][a:b,4]/U[a-1:b-1]-1
        m=(x>.0215).sum()
        if m: print('  ',o['coin'],T(o['t2'])[:11],'->',T(n['t'])[:11],'we %.3f ratio %.4f-%.4f'%(o['we2'],o['we2']/1.248,n['we']/1.248),'max %.4f minutes %d'%(x.max(),m),'last minutes',np.round(x[-3:],4),'next',n['ty'] or 'none')
