import json,numpy as np
z=np.load('em.npz');R=z['R'];N=z['N'];I=json.load(open('emI.json'));mk=np.array([i[3] for i in I])
out=[]
for i in range(len(N)):
    for j in range(i,len(N)):
        if N[i]<40: continue
        ng=(N[i]*N[j])**.5;k=np.argmin(abs(np.log(N/ng)))
        r=np.maximum(np.maximum(R[:,i],R[:,j]),R[:,k]); rs=np.sort(r)
        for d in np.arange(.010,.032,.0002):
            band=((abs(r-d)<5e-4)&(mk==1)).sum(); ab=(r>d+8e-4).sum(); ctl=((abs(r-d+.003)<2e-3)).sum()/4
            out.append((band-.5*ab-ctl,band,ab,ctl,N[i],N[j],round(d,4)))
out.sort(reverse=True);print(*[tuple(float(x) for x in o) for o in out[:30]],sep='\n')
i,j=np.argmin(abs(N-180)),np.argmin(abs(N-430));k=np.argmin(abs(N-275));r=np.maximum(np.maximum(R[:,i],R[:,j]),R[:,k])
print(np.histogram(r[mk==1],bins=np.arange(-.02,.04,.001)))
