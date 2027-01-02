from em4 import *
E5=np.load('em5.npy');ex=np.array([x[3] for x in X])
print('exact 1m rows',ex.sum())
out=[]
for i in range(170-150,240-150,2):
    for j in range(500-150,545-150):
        k=int(round((fine[i]*fine[j])**.5))-150
        r=np.maximum(np.maximum(E_[:,i],E_[:,j]),E_[:,k]);q=np.maximum(np.maximum(E5[:,i],E5[:,j]),E5[:,k])
        for d in np.arange(.0205,.0225,5e-5):
            e=r-d;f=q-d
            A=np.exp(-.5*(e/1.2e-4)**2).sum();B=np.exp(-.5*(f/5e-4)**2).sum()
            # log-lik mixture: limited w.p. .45, else uniform below over 1.5%
            s=np.where(ex==1,.7e-4,1.5e-4)
            LL=np.log(.45*np.exp(-.5*(e/s)**2)/(s*2.507)+.52*((e<0)&(e>-.04))/.04+.03/.06).sum()
            s=5e-4;L2=np.log(.45*np.exp(-.5*(f/s)**2)/(s*2.507)+.52*((f<0)&(f>-.04))/.04+.03/.06).sum()
            out.append((LL+L2,LL,L2,int(fine[i]),int(fine[j]),round(d,5),round(A,1),round(B,1)))
out.sort(reverse=True);print(*[tuple(round(float(z),5) for z in o) for o in out[:12]],sep='\n')
m=out[0][0]
S3=[o for o in out if o[0]>m-4.0];print('dLL<4 ranges',[ (min(o[k] for o in S3),max(o[k] for o in S3)) for k in(3,4,5)])
i,j,d=out[0][3]-150,out[0][4]-150,out[0][5];k=int(round((fine[i]*fine[j])**.5))-150
r=np.maximum(np.maximum(E_[:,i],E_[:,j]),E_[:,k])
for a,x in sorted(zip(r,X),key=lambda z:z[0]):
    if a>.018: print('%.5f'%(a-d),time.strftime('%m-%d %H:%M:%S',time.gmtime(x[0]/1e3)),x[1],x[2],'exact' if x[3] else '','tick %.5f'%(10.0**math.floor(math.log10(x[2])-4)/x[2]),'argmax',['s0','s1','mid'][int(np.argmax([E_[X.index(x) if 0 else [id(y) for y in X].index(id(x)),q] for q in(i,j,k)]))])
