"""Unstuck EMA: for each spell with ratio>.917, highest price/upper-band before the cut vs at the cut."""
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from tr import *
def ema(c,s):
    a=2/(s+1);o=np.empty(len(c));e=c[0]
    for i,x in enumerate(c): e=a*x+(1-a)*e;o[i]=e
    return o
CASES=[('ZRO','02-19 16:22:22','02-19 17:20:49',1.4679),('WLD','05-28 16:25:16','05-29 00:23:41',.28891),('ETHFI','09-15 17:36:53','09-17 01:32:09',.59998),('NEAR','10-23 23:27:13','10-25 15:50:49',4.5606),('NEAR','10-27 07:49:22','10-27 12:39:34',4.5803),('LIT','11-14 20:58:18','11-15 02:14:05',2.908),('LIT','11-15 02:15:45','11-15 02:17:25',2.9337),('ONDO','12-22 00:21:50','12-22 01:04:37',.15614),('ONDO','12-22 06:17:50','12-22 09:30:21',.15628)]
ms=lambda s:int(dt.datetime.strptime('2026-'+s+'+0000','%Y-%m-%d %H:%M:%S%z').timestamp()*1000)
Z={}
def load():
    for c,a,b,px in CASES:
        R,_=cand(c,ms(b)); k=(c,R[0][0])
        if k not in Z: Z[k]=(np.array([r[0] for r in R]),np.array(R),{})
        yield c,ms(a),ms(b),px,Z[k]
def val(Zk,s):
    if s not in Zk[2]: Zk[2][s]=ema(Zk[1][:,4],s)
    return Zk[2][s]
def ev(s0,s1):
    out=[]
    for c,a,b,px,z in load():
        U=np.maximum(np.maximum(val(z,s0),val(z,s1)),val(z,(s0*s1)**.5))
        i=np.searchsorted(z[0],a,'right'); j=np.searchsorted(z[0],b,'right')-1  # j = minute of the cut
        cl=z[1][i:j,4]/U[i-1:j-1]-1; hi=z[1][i:j,2]/U[i-1:j-1]-1
        out.append((c,px/U[j-1]-1,cl.max() if len(cl) else -9,hi.max() if len(hi) else -9, T(int(z[0][i+hi.argmax()])) if len(hi) else ''))
    return out
if __name__=='__main__':
    G=[20,45,90,150,240,360,480,600,720,900,1100,1400,1800]
    res=[]
    for i,s0 in enumerate(G):
        for s1 in G[i:]:
            e=ev(s0,s1); res.append((max(x[2] for x in e)-min(x[1] for x in e),s0,s1,min(x[1] for x in e),max(x[1] for x in e),max(x[2] for x in e),max(x[3] for x in e)))
    res.sort()
    for r in res[:14]: print('gap %.4f spans %d %d min at cut %.4f max at cut %.4f max close before %.4f max high before %.4f'%r)
    for x in ev(*res[0][1:3]): print(x)
