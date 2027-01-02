# per-minute Hyperliquid log range, quote volume and close from the finest candles still served
import numpy as np,os,json,glob,mdl,trips
from r1m import D
A0=1794360000000-0  # 11 Nov 2026
def build(A0,ivs,coins,f):
    N=int((1798876800000+6*3600000-A0)//60000);k={iv:mdl.fit(iv,mdl.ent)[0] for iv in ivs}
    out={}
    for c in coins:
        a=np.full((3,N),np.nan)
        for iv in ivs:
            if mdl.bars(c,iv) is None or not len(mdl.bars(c,iv)[0]): continue
            b,ms,z=mdl.est(c,iv,k[iv]);m=ms//60000
            i=((b[:,0]-A0)//60000).astype(int)
            qv=b[:,5]*(b[:,2]+b[:,3]+b[:,4])/3/m
            for j,o,cl,q,l in zip(i,b[:,1],b[:,4],qv,z):
                if j<0 or j+m>N: continue
                a[0,j:j+m]=l;a[1,j:j+m]=q;a[2,j:j+m]=o+(cl-o)*np.arange(1,m+1)/m
        if c in D:
            j=(D[c][0]-A0)//60000;n=min(len(D[c][1]),N-j)
            for q in(0,1,2):a[q,j:j+n]=D[c][q+1][:n]
        out[c]=a
    np.save(f,out,allow_pickle=True)
if __name__=='__main__':
    cs=sorted({os.path.basename(p)[:-9] for p in glob.glob('hl/*_15m.json')})
    print(len(cs));print([ (c,trips.T(mdl.bars(c,'15m')[0][0,0])) for c in cs[:3]])
    build(A0,['15m','5m'],cs,'g15.npy')
