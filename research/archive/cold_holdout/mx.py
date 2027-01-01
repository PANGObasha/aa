from core import *
from multiprocessing import Pool
def j(a):return go(rnd(*a))[1]
with Pool(4) as p:
    for m in MK_:G=np.array(p.map(j,[(m,s) for s in range(200)]));print(m,'max',G.max(),'above rule',(G>=go(rule)[1]).sum())
