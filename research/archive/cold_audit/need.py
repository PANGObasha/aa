import json,glob,numpy as np,time,sys
D0=1625097600000;CUT=1793577600000;DAY=86400000;ND=(CUT-D0)//DAY
cs=sorted(p[2:-5] for p in glob.glob('d/*.json'));V=np.full((len(cs),ND),0.);P=V*np.nan
for k,c in enumerate(cs):
    a=np.array(json.load(open(f'd/{c}.json')))
    if len(a):j=((a[:,0]-D0)//DAY).astype(int);V[k,j]=a[:,5];P[k,j]=a[:,4]
rank=np.argsort(np.argsort(-V,0),0)
mon=np.array([time.strftime('%Y-%m',time.gmtime((D0+d*DAY)/1e3)) for d in range(ND)]);ms=sorted(set(mon))
if __name__=='__main__':
  for R in(15,18,20,25):
    hit=np.array([[((rank[k]<R)&(V[k]>0)&(mon==m)).any() for m in ms] for k in range(len(cs))])
    H=hit.copy();H[:,1:]|=hit[:,:-1];H[:,:-1]|=hit[:,1:]
    live=np.array([[(V[k]>0)[mon==m].sum() for m in ms] for k in range(len(cs))])
    bars=(H*live).sum()*96;print(R,hit.sum(0).tolist(),H.sum(),'coin-months; requests',bars//300, 'min at 7.5/s',bars/300/7.5/60)
  print((V>0).sum(0)[::90])
