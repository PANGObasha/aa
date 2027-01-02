# every idle minute and every placed first order, 30 Dec - 2 Jan, exact Hyperliquid 1m candles
import numpy as np,fit2,trips,sys
from idle import out,ent,D,ema
from ex2 import Q
S=(204,521,(204*521)**.5)
w=[x for x in out if not x[3]]
T=[q['t'] for q in Q]+[x[0]*60000 for x in w];nQ=len(Q);y=np.array([ent.index(q['coin']) for q in Q])
mat=lambda k,s:np.array([[ema(c,k,t,s) for c in ent] for t in T])
low=np.minimum.reduce([mat(3,s) for s in S]);px=np.array([[D[c][3][int(t//60000-D[c][0]//60000-1)] for c in ent] for t in T]);E=px/(low*1.0217)-1
L=mat(1,119)
def cons(V,L,keep,wt,g=.002):
    s=fit2.score(V,L,E,None,keep,wt,ret=True);t=s.argmax(1)
    return int((t[:nQ]==y).sum()),int((E[np.arange(len(T)),t]>g)[nQ:].sum())
if __name__=='__main__':
    print('placed',nQ,'idle',len(w))
    V=mat(2,520)
    for wt in((0,0,1),(0,.01,.99),(0,.02,.98),(0,.05,.95),(0,.1,.9),(0,.15,.85),(0,.2,.8),(.02,0,.98),(.05,0,.95),(.1,0,.9),(.2,0,.8)):print('weights vol/ready/volat',wt,cons(V,L,24,wt))
    for sl in(117,118,119,120,121):print('volatility span',sl,cons(V,mat(1,sl),24,(0,0,1)))
    for sv in(30,60,119,120,180,240,360,520,720,1000,1440):
        v=mat(2,sv);print('volume span',sv,'keep:',' '.join('%d:%d+%d'%((k,)+cons(v,L,k,(0,0,1))) for k in(5,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,22,24,28,57)))
