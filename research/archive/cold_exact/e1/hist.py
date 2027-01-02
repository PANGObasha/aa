from trail import *
import numpy as np
from vol2 import feat,bars
from collections import Counter,defaultdict
WG=1.139689
def dec(a,c): return round(a,6-META[c]['szDecimals'])
def pred(o,hr,L,s=.01492,vw=34.55,w=5.838,n=380.4):
    c=o['c'];a=dec(o['c0']/o['s0'],c);T,v=bars(c);t=o['t']-hr*3600000
    if t<T[0]+385*3600000: return None
    a0=s*(1+vw*feat(c,t,n,381)); px=a*(1-a0-s*w*o['c0']/L); tk=tick(px,c)
    from ex import round_dn,hl_buy
    return hl_buy(round_dn(px,tk),tk),tk,a
if __name__=='__main__':
    res=defaultdict(list)
    for o in O.values():
        if o['ty'] not in('0004','0005','0006') or o['t']<1780900000000 or o['cr']: continue
        if o['s0']<=0: continue
        L=WG*raw(o['t']);r=[]
        for h in (0,1,2):
            p=pred(o,h,L)
            if p: r.append((round((o['pmax']-p[0])/p[1]),(o['pmax']-p[0])/p[2]*1e4))
        if not r: continue
        b=min(r,key=lambda z:abs(z[0]));m=time.strftime('%y-%m-%d',time.gmtime(o['t']/1e3));k=m[:5]+('a' if m[6:]<'11' else 'b' if m[6:]<'21' else 'c');res[k].append(b+(o['c'],m,o['ty'],abs(o['q']/o['s0']-1.33)*o['s0']<=step(o['c'])*.51))
    for k in sorted(res):
        v=res[k];print(k,len(v),'exact %d'%sum(z[0]==0 for z in v),'<=1tick %d'%sum(abs(z[0])<=1 for z in v),'median bps %.2f'%np.median([abs(z[1]) for z in v]),'p90 %.1f'%np.percentile([abs(z[1]) for z in v],90),'ddf ok %d/%d'%(sum(z[5] for z in v if z[4]=='0004'),sum(z[4]=='0004' for z in v)))
    json.dump(res,open('histres.json','w'),default=str)
