import json,math,numpy as np,os
from emfit import load as hl
S=json.load(open('initorders.json'));M={}
def ld(c):
    p=f'/home/user/aa/research/data/okx/{c}.json'
    if not os.path.exists(p): return None
    x=json.load(open(p)); 
    return int(x[0][0])//60000,np.array([float(r[4]) for r in x]),np.array([float(r[3]) for r in x]),np.array([float(r[2]) for r in x])
def series(c):
    o=ld(c)
    if o is None or not(os.path.exists(f'hl15m/{c}.json')): return None
    b,v,lo,hi=o; h0,hv,src=hl(c)
    # basis on HL marks
    r=json.load(open(f'hl15m/{c}.json'));t=np.array([x['t']//60000+14 for x in r]);p=np.array([float(x['c']) for x in r])
    if os.path.exists(f'hl5m/{c}.json'):
        r=json.load(open(f'hl5m/{c}.json'));t2=np.array([x['t']//60000+4 for x in r]);p2=np.array([float(x['c']) for x in r]);m=t<t2[0];t=np.r_[t[m],t2];p=np.r_[p[m],p2]
    m=(t>=b)&(t<b+len(v));t=t[m];p=p[m];bs=np.log(p/v[t-b]);g=np.arange(b,b+len(v));k=np.exp(np.interp(g,t,bs));return b,v*k,lo*k,hi*k

if __name__=='__main__':
    spans=sorted(set(int(round(60*1.025**i)) for i in range(95)));R=[];I=[]
    for t,c,p,mk,oid in S:
        if t<1794500000000: continue
        if c not in M: M[c]=series(c)
        if M[c] is None: continue
        b,v,lo,hi=M[c];k=t//60000-b
        if k<700 or k>=len(v): continue
        row=[]
        for n in spans:
            a=2/(n+1);w=a*(1-a)**np.arange(n-1,-1,-1.);w[0]=(1-a)**(n-1);row.append(float((w*v[k-n:k]).sum()))
        R.append(np.log(p/np.array(row)));I.append((t,c,p,mk,oid,p/v[k-1]-1,p/lo[k]-1,p/hi[k]-1))
    np.savez('em1.npz',R=np.array(R),N=spans);json.dump(I,open('em1I.json','w'));print(len(R))
    g=np.array([i[5] for i in I])*1e4;print(np.percentile(g,[5,25,50,75,95]))
