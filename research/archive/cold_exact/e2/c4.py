from c3 import *
X=data(lambda o:o['we']<.745)
A0=np.array([x[0] for x in X]);w=np.array([x[1] for x in X]);t=np.array([x[2] for x in X]);p=np.array([x[3] for x in X]);B=np.array([x[8] for x in X])
sz=np.array([META[x[5]]['szDecimals'] for x in X])
dec=6-sz; sg=5-np.floor(np.log10(A0)).astype(int)
V={'raw':A0,'dec':np.array([round(a,int(d)) for a,d in zip(A0,dec)]),'dec+1':np.array([round(a,int(d)+1) for a,d in zip(A0,dec)]),'sig6':np.array([round(a,int(d)) for a,d in zip(A0,sg)]),'min':np.array([round(a,int(min(d,q))) for a,d,q in zip(A0,dec,sg)]),'sig5':np.array([round(a,int(d)-1) for a,d in zip(A0,sg)])}
for n,A in V.items():
    d=np.round((price(A,w,t,.01346,.00462,1.248)-p)/t); print(n,(d==0).sum(),(abs(d)<=1).sum(),len(d),collections.Counter(d.astype(int)).most_common(8))
A=V[max(V,key=lambda n:(np.round((price(V[n],w,t,.01346,.00462,1.248)-p)/t)==0).sum())]
if __name__=='__main__':
    R=[]
    for s in np.arange(.01345,.01347,.000001):
        for e in np.arange(.00455,.0047,.00001): R.append(((np.round((price(A,w,t,s,e,1.248)-p)/t)==0).sum(),round(s,7),round(e,6)))
    R.sort(reverse=True);print(R[:12])
    for mul in (.97,.98,.99,1.01,1.02,1.03):
        d2=np.round((price(A,w*mul,t,.01346,.00462,1.248)-p)/t);print(mul,(d2==0).sum())
    d=np.round((price(A,w,t,.01346,.00462,1.248)-p)/t)
    anyb=np.zeros(len(d),bool)
    for mul in np.arange(.98,1.0201,.001): anyb|=np.round((price(A,w*mul,t,.01346,.00462,1.248)-p)/t)==0
    print('ok with balance within 2%',anyb.sum(),len(d))
    for i in np.where(~anyb)[0]: print(T(X[i][4]),X[i][5],'we %.4f'%w[i],'avg',A0[i],'px',p[i],'pred',price(A,w,t,.01346,.00462,1.248)[i],'d',d[i],'q/pos %.3f'%(X[i][6]/X[i][7]))
