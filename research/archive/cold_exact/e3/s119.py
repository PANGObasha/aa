import numpy as np,trips,fit2
from picks import P
A0=1794360000000;G=np.load('g2.npy',allow_pickle=True).item()
al=trips.load();ent=sorted({r['coin'] for r in al if r['coin'] in G})
t1=P[0]['t'];R=[r for r in al if A0+1500*60000<r['t']<t1]+P;R=[r for r in R if r['coin'] in ent];y=np.array([ent.index(r['coin']) for r in R]);t=np.array([r['t'] for r in R])
B=[('12-24 Nov',0,1795564800000),('25 Nov-5 Dec',1795564800000,1796515200000),('6-15 Dec',1796515200000,1797379200000),('16-29 Dec',1797379200000,1798591500000),('30 Dec-2 Jan',1798591500000,9e15)]
if __name__=='__main__':
    print(len(R));S=[90,100,110,114,116,117,118,119,120,121,122,124,128,135,150,180,240]
    for n,a,b in B:
        g=(t>=a)&(t<b);print(n,g.sum(),' '.join('%d:%.2f'%(s,fit2.score(*fit2.prep(G,A0,[r for r,q in zip(R,g) if q],ent,119,s),y[g],28,(0,0,1)).mean()) for s in S))
