"""Exact fit of grid-close price: s + k*we, tick aware."""
from st import *
import numpy as np, math, collections, sys
def sig(x,n): return round(x,n-1-int(math.floor(math.log10(abs(x))))) if x else 0
def tick(c,p):
    d=6-META[c]['szDecimals']; return max(10.0**-d, 10.0**(math.floor(math.log10(p))-4))
def rows(pred):
    R=[]
    for o in O:
        if o['ty']!='0007' or o['taker'] or not pred(o): continue
        c=o['coin'];a=o['avg'];tk=tick(c,o['px0']);ps=10.0**-(6-META[c]['szDecimals'])
        R.append((o['we'],(o['px0']-tk)/a-1,o['px0']/a-1,o['t'],c,tk/a,o['px0'],a))
    return R
def best(R,ks,tol=0):
    w=np.array([r[0] for r in R]);lo=np.array([r[1] for r in R])-tol;hi=np.array([r[2] for r in R])+tol
    B=(0,)
    for k in ks:
        a=lo-k*w;b=hi-k*w
        e=np.r_[a,b];d=np.r_[np.ones(len(a)),-np.ones(len(b))];i=np.lexsort((d*1.0,e));cs=np.cumsum(d[i]);j=cs.argmax()
        if cs[j]>B[0]: B=(cs[j],k,e[i][j],e[i][min(j+1,len(i)-1)])
    return B
if __name__=='__main__':
    for m in range(1,13):
        R=rows(lambda o:T(o['t'])[:2]=='%02d'%m and o['we']<.0135 )
        R2=rows(lambda o:T(o['t'])[:2]=='%02d'%m and o['we']<.74 )
        print(m,len(R),best(R,[-.00709]),len(R2),best(R2,np.arange(-.0074,-.0067,.000002),2e-6))
