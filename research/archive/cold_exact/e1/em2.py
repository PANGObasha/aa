import json,numpy as np
z=np.load('em1.npz');R=z['R'];N=z['N'];I=json.load(open('em1I.json'));mk=np.array([i[3] for i in I]);g=np.array([i[5] for i in I])
# spread-wide upper edge: score
out=[]
for i in range(len(N)):
    for j in range(i,len(N)):
        ng=(N[i]*N[j])**.5;k=np.argmin(abs(np.log(N/ng)))
        r=np.maximum(np.maximum(R[:,i],R[:,j]),R[:,k])
        h,e=np.histogram(r[(r>.009)&(r<.035)],bins=np.arange(.009,.0351,.0005))
        cum=(r[:,None]>e[None,1:]).sum(0)
        q=h[1:-1]-.5*(h[:-2]+0*h[2:])-.5*cum[1:-1]
        m=q.argmax();out.append((q[m],int(h[m+1]),int(h[m]),int(cum[m+1]),int(N[i]),int(N[j]),round(e[m+1]+.00025,5)))
out.sort(reverse=True);print(len(R),*out[:25],sep='\n')
