# lower bound for the number of coins kept by the volume filter since 26 Nov, and noise of the OKX comparison
import numpy as np,fit2,trips
from s2 import RR,ya,ent,G,A0
for sv in(60,119,240,520,1000,1440):
    V,_,_=fit2.prep(G,A0,RR,ent,sv,119);j=np.arange(len(ya));rk=(V>V[j,ya][:,None]).sum(1)+1;o=np.argsort(-rk)[:5]
    print(sv,[(ent[ya[i]],trips.T(RR[i]['t'])[:5],int(rk[i])) for i in o])
