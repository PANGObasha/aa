import json,numpy as np
z=np.load('em.npz');R=z['R'];N=z['N'];I=json.load(open('emI.json'));mk=np.array([i[3] for i in I]);gap=np.array([i[5] for i in I])
out=[]
for i in range(len(N)):
    for j in range(i,len(N)):
        ng=(N[i]*N[j])**.5;k=np.argmin(abs(np.log(N/ng)))
        r=np.maximum(np.maximum(R[:,i],R[:,j]),R[:,k])
        for d in np.arange(.010,.032,.0002):
            band=((abs(r-d)<4e-4)&(mk==1)).sum(); ab=(r>d+6e-4).sum(); ctl=((abs(r-d+.002)<1e-3)).sum()/2.5
            out.append((band-ab-ctl,band,ab,round(ctl,1),N[i],N[j],round(d,4)))
out.sort(reverse=True);print(len(R));print(*out[:25],sep='\n')
