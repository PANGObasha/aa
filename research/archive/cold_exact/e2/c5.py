import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from c4 import *
A=np.array([x[0] for x in X]);AD=V['dec']
def pB(A,w,t,s,e,L=1.248): return up(A*(1+s)+(A*(e-s))*np.minimum(1,w/L),t)
def pC(A,w,t,s,e,L=1.248): # fine inner step
    return pB(A,w,t,s,e,L)
if __name__=='__main__':
    mon=np.array([int(T(x[4])[:2]) for x in X])
    best=[]
    for s in np.arange(.01344,.01350,.000002):
        for e in np.arange(.0045,.0049,.00002):
            best.append(((np.round((pB(AD,w,t,s,e)-p)/t)==0).sum(),round(s,6),round(e,5)))
    best.sort(reverse=True);print(best[:8])
    s,e=.01346,.00463
    okA=np.round((price(AD,w,t,s,e,1.248)-p)/t)==0; okB=np.round((pB(AD,w,t,s,e)-p)/t)==0
    print('A',okA.sum(),'B',okB.sum(),'either',(okA|okB).sum(),'A only',(okA&~okB).sum(),'B only',(okB&~okA).sum())
    for m in range(1,13):
        k=mon==m; print(m,k.sum(),'A',okA[k].sum(),'B',okB[k].sum(),'either',(okA|okB)[k].sum(),'Aonly',(okA&~okB)[k].sum(),'Bonly',(okB&~okA)[k].sum())
    dz=dec-np.round(-np.log10(t)).astype(int)  # room between max decimals and 5sig tick
    print('tick finer available',collections.Counter(zip(dz[okB&~okA],['Bonly']*999)),collections.Counter(zip(dz[okA&~okB],['Aonly']*999)))
    print('Bonly by coin',collections.Counter(X[i][5] for i in np.where(okB&~okA)[0]).most_common(12));print('Aonly',collections.Counter(X[i][5] for i in np.where(okA&~okB)[0]).most_common(12))
