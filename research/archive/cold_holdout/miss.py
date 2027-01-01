from core import *
t=set(cs[k] for i,k in enumerate(base[S1-1:N]) for k in [k] if GOOD[k,S1-1+i])
print(len(ok),'missing 1m among top picks:',*[c for c in t if not np.isfinite(F1['c'][cs.index(c)]).all()])
