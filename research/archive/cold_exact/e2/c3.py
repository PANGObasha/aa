from c2 import *
up=lambda x,t: np.ceil(np.round(x/t,7))*t
def data(pred):
    X=[(o['avg'],o['we'],tick(o['coin'],o['px0']),o['px0'],o['t'],o['coin'],o['q'],o['pos'],o['bal'],o['oid']) for o in O if o['ty']=='0007' and not o['taker'] and pred(o)]
    return X
def price(A,w,t,s,e,L):
    a=up(A*(1+s),t);b=up(A*(1+e),t); return up(a+(b-a)*np.minimum(1,w/L),t)
def score(X,s,e,L=1.248):
    A,w,t,p=(np.array([x[i] for x in X]) for i in range(4))
    return np.round((price(A,w,t,s,e,L)-p)/t)
if __name__=='__main__':
    for m in range(2,13):
        X=data(lambda o:T(o['t'])[:2]=='%02d'%m and o['we']<.745)
        bestv=[]
        for s in np.arange(.01344,.01351,.000002):
            for e in np.arange(.0044,.0049,.00001):
                d=score(X,s,e); bestv.append(((d==0).sum(),(abs(d)<=1).sum(),round(s,6),round(e,6)))
        mx=max(b[0] for b in bestv); top=[b for b in bestv if b[0]>=mx-1]
        print(m,len(X),mx,'within1',max(b[1] for b in top),'s',min(b[2] for b in top),max(b[2] for b in top),'e',min(b[3] for b in top),max(b[3] for b in top),top[0])
