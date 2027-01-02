import glob,numpy as np,sys,collections
O='/home/user/aa/research/data/okx_15m_long/';G=collections.defaultdict(list)
for f in sorted(glob.glob('p/*.npy')):
    a=np.load(f)
    if len(a):G[f[2:].split('.')[0]].append(a)
n=0
for c,x in G.items():a=np.concatenate(x);a=a[np.unique(a[:,0],return_index=True)[1]];assert a[-1,0]<1793577600000;np.save(O+c+'.npy',a);n+=len(a)
print(len(G),'coins',n,'bars')
