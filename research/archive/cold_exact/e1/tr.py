from hist import *
from em1 import series
ev=[]
L=list(O.values())
last={}
for o in L:
    if o['ty']=='0003': ev.append((o,last.get(o['c'])))
    last[o['c']]=o
for o,p in ev:
    c=o['c'];b=raw(o['t']-1);a=o['c0']/o['s0'];T=None
    try: v=feat(c,o['t'],380.4,381) if o['t']>1782400000000 else float('nan')
    except Exception: v=float('nan')
    s='%s %s ratio %.4f v %.5f px/pprice %.4f since prev %s %.1fmin'%(time.strftime('%m-%d %H:%M:%S',time.gmtime(o['t']/1e3)),c,o['c0']/b/1.248,v,o['pmax']/a-1,p['ty'],(o['t']-p['t1'])/6e4)
    try: z=series(c)
    except Exception: z=None
    if z and o['t']>1794000000000:
        B,cl,lo,hi=z;k0=p['t1']//60000-B;k=o['t']//60000-B
        l=lo[k0:k+1];h=hi[k0:k+1];m=l.argmin();s+=' | min/pprice %.4f at %d/%d; max since min incl last %.4f, excl last min %.4f'%(l[m]/a-1,m,len(l)-1,h[m:].max()/l[m]-1,(h[m:-1].max() if m<len(h)-1 else l[m])/l[m]-1)
        m2=l[:-1].argmin() if len(l)>1 else 0
    print(s)
