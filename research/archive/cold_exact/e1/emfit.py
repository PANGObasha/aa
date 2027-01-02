import json,math,numpy as np,sys,time
S=json.load(open('initorders.json'));M={}
def load(c):
    """1m closes: coarse HL bars interpolated, finer where available"""
    out={}
    for iv,m in(('15m',15),('5m',5),('1m',1)):
        try:r=json.load(open(f'hl{iv}/{c}.json'))
        except FileNotFoundError: continue
        t=np.array([b['t']//60000+m-1 for b in r]);p=np.log([float(b['c']) for b in r])
        g=np.arange(t[0],t[-1]+1);v=np.interp(g,t,p);out[iv]=(t[0],np.exp(v))
    base=max(out.values(),key=lambda z:len(z[1]));b0,v=base;v=v.copy();src=np.full(len(v),15 if '15m' in out else 5)
    for iv,m in(('5m',5),('1m',1)):
        if iv in out:
            a,w=out[iv];s=a-b0
            if s<0: w=w[-s:];s=0
            n=min(len(w),len(v)-s);v[s:s+n]=w[:n];src[s:s+n]=m
    return b0,v,src
import os
N=sorted(set([int(round(20*1.06**i)) for i in range(75)]))
if __name__=='__main__':
    spans=[float(n) for n in N]
    R=[];I=[]
    for t,c,p,mk,oid in S:
        if t<1794300000000: continue
        if c not in M: M[c]=load(c)
        b0,v,src=M[c];k=t//60000-b0
        if k-2000<0 or k>len(v): continue
        row=[]
        for n in spans:
            nc=math.ceil(n);a=2/(n+1);w=a*(1-a)**np.arange(nc-1,-1,-1.);w[0]=(1-a)**(nc-1);row.append(float((w*v[k-nc:k]).sum()))
        R.append(np.log(p/np.array(row)));I.append((t,c,p,mk,int(src[k-1]),p/v[k-1]-1))
    np.savez('em.npz',R=np.array(R),N=spans);json.dump(I,open('emI.json','w'));print(len(R),sum(i[3] for i in I))
