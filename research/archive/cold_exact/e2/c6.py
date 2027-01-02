import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from c4 import *
from ex import *
mon=[int(T(x[4])[:2]) for x in X]
def run(s,e,L=1.248,A=V['dec'],step=lambda i:float('%.10g'%t[i]),mul=1):
    return np.array([round((close_px(A[i],w[i]*mul,step(i),s,e,L)-p[i])/t[i]) for i in range(len(X))])
if __name__=='__main__':
    for n in V:
        for nm,st in [('tick5',lambda i:float('%.10g'%t[i])),('min',lambda i:float('%.10g'%10.0**-dec[i]))]:
            d=run(.01346,.00463,A=V[n],step=st); print(n,nm,(d==0).sum(),collections.Counter(d).most_common(5))
