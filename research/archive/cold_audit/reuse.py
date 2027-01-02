import json,os,numpy as np
from dl import jobs
W='/home/user/aa/research/data/okx_15m_wide/';n=0;C={}
for m,c,a,b in jobs:
    p=f'p/{c}.{m}.npy'
    if m<'2026-02' or os.path.exists(p) or not os.path.exists(W+c+'.json'):continue
    if c not in C:C[c]=np.array([[float(r[j]) for j in(0,1,2,3,4,7)] for r in json.load(open(W+c+'.json'))])
    x=C[c];x=x[(x[:,0]>=a)&(x[:,0]<b)]
    if len(x)>=(b-a)/9e5-4:np.save(p,x);n+=1
print('reused',n)
