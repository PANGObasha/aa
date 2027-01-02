from em1 import *
import bisect,time
from trail import O as OO
lastsell=sorted(o['t1'] for o in OO.values() if o['side']=='A' and o['s1']<1e-9)
C=[]
for oid,o in OO.items():
    if o['ty']!='0000' or o['s0']>0 or o['cr'] or not 1780900000000<o['t']<1794500000000: continue
    w=(o['t']-lastsell[bisect.bisect_left(lastsell,o['t'])-1])/1e3
    if w>300: C.append((o['t'],o['c'],o['pmax']))
fine=np.arange(150,640)
def ema(v,n):
    nc=math.ceil(n);a=2/(n+1);w=a*(1-a)**np.arange(nc-1,-1,-1.);w[0]=(1-a)**(nc-1);return float(w@v[-nc:])
cache={};E=[];T=[]
for t,c,p in C:
    f=f'/home/user/aa/research/data/okx_15m_long/{c.replace('kSHIB','SHIB').replace('kPEPE','PEPE').replace('kBONK','BONK')}.npy'
    if not os.path.exists(f) or not os.path.exists(f'hl1h/{c}.json'): continue
    if c not in cache:
        x=np.load(f);tt=np.array([int(r[0])//60000+14 for r in x]);pp=np.log([float(r[4]) for r in x])
        h=json.load(open(f'hl1h/{c}.json'));ht=np.array([b['t']//60000+59 for b in h]);hp=np.log([float(b['c']) for b in h])
        cache[c]=(tt,pp,ht,hp)
    tt,pp,ht,hp=cache[c];k=t//60000;g=np.arange(k-641,k)
    if g[0]<max(tt[0],ht[0]) or g[-1]>tt[-1]: continue
    m=(ht>=g[0]-120)&(ht<=g[-1]+60);bs=hp[m]-np.interp(ht[m],tt,pp)
    v=np.exp(np.interp(g,tt,pp)+np.median(bs));E.append([np.log(p/ema(v,n)) for n in fine]);T.append((t,c,p))
E=np.array(E);print(len(C),len(E));np.save('em5.npy',E)
for sig in (3e-4,6e-4):
    out=[]
    for i in range(0,340,8):
        for j in range(i+20,490,8):
            k=int(round((fine[i]*fine[j])**.5))-150;r=np.maximum(np.maximum(E[:,i],E[:,j]),E[:,k])
            for d in np.arange(.016,.028,2e-4):
                e=r-d;out.append((np.exp(-.5*(e/sig)**2).sum()-.5*(e>2e-3).sum(),int(fine[i]),int(fine[j]),round(d,5),int((abs(e)<2*sig).sum()),int((e>2e-3).sum())))
    out.sort(reverse=True);print(sig,*out[:10],sep='\n')
i,j,k=211-150,520-150,331-150;r=np.maximum(np.maximum(E[:,i],E[:,j]),E[:,k])
for a,b in((1780e9,1788.2e9),(1788.2e9,1791e9),(1791e9,1795e9)):
    q=r[[a<x[0]<b for x in T]];print(len(q),np.histogram(q,bins=np.arange(.01,.03,.001))[0])
