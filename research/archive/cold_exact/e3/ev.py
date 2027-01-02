import numpy as np,trips,sys
from r1m import D,ema
from fit1 import ent,R,S0,S1
sl=float(sys.argv[1]);al=sorted(trips.load(),key=lambda r:r['t'])
def E(c,t): 
    low=min(ema(c,3,t,s) for s in(S0,S1,(S0*S1)**.5));return D[c][3][int(t//60000-D[c][0]//60000-1)]/(low*1.0217)-1
for r in R:
    prev=max((q['end'] for q in al if q['end'] and q['end']<=r['t']),default=None)
    print('==',r['coin'],trips.T(r['t']),'taker' if r['taker'] else 'maker','flat since',trips.T(prev))
    T=sorted({r['t']-60000*k for k in (0,1,2,3,5,8,12,20,30,45) if r['t']-60000*k>=prev-120000})
    for t in T:
        v=sorted(ent,key=lambda c:-ema(c,2,t,520))[:30]
        l=sorted(v,key=lambda c:-ema(c,1,t,sl))[:5]
        if r['coin'] not in l:l.append(r['coin'])
        print('  ',trips.T(t)[6:],' '.join(f"{c}:{ema(c,1,t,sl)*1e4:.1f}/{E(c,t)*100:+.1f}" for c in l))
