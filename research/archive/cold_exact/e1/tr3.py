from tr import *
import os
for o,p in ev:
    f=f"/home/user/aa/research/data/okx_15m_long/{o['c']}.npy"
    if not os.path.exists(f) or o['t']>1793500000000: continue
    x=np.load(f);b=(o['t']//900000)*900000;s=(p['t1']//900000+1)*900000
    m=x[(x[:,0]>=s)&(x[:,0]<=b)];a=o['c0']/o['s0']
    if len(m)<1: print('@',ts(o['t']),o['c'],'no full bar','crossed',o['cr'],'px/pp %.5f'%(o['pmax']/a-1));continue
    # lower bound on running retrace using only completed bars >=1 bar before; min from strictly earlier bars
    lb=0;mn=1e9;T=''
    for r in m:
        if r[0]<b and mn<1e8 and r[2]/mn-1>lb: lb=r[2]/mn-1;T=ts(r[0])[6:11]
        mn=min(mn,r[3])
    print('@',ts(o['t']),o['c'],'crossed',o['cr'],'ret seen before trigger bar %.4f at %s; px/min %.4f; px/pp %.5f min/pp %.4f'%(lb,T,o['pmax']/mn-1,o['pmax']/a-1,mn/a-1))
