import pickle,sys
from cmp import *
import daily
from concurrent.futures import ThreadPoolExecutor
T,_,_=simulate(m,RULE,S0,N);rng=np.random.default_rng(5)
deep=[t for t in T if t[4]>.3];rest=[t for t in T if t[4]<=.3]
pick=[*deep,*[rest[i] for i in rng.choice(len(rest),150,replace=False)]];print('trips deep(>0.3)',len(deep),'sample of rest 150 of',len(rest))
def one(t):
    k=t[2];c=m['coins'][k];a=t[0];L=min(t[1]-a+1+96,N-a);t0=m['t0']+a*BAR;X=[]
    lim=t0
    # fetch to the 15m exit plus 6 hours
    L=min(t[1]-a+1+24,N-a)
    r=daily.span(c+'-USDT-SWAP','1m',t0,t0+L*BAR)
    x=np.full((5,1,L*15),np.nan);r=np.array(r);j=((r[:,0]-t0)//60000).astype(int);x[:4,0,j]=r[:,1:5].T
    q={n:x[i] for i,n in enumerate('ohlc')};q['reach']=np.repeat(m['reach'][k:k+1,a:a+L],15,1);q['exit_ema']=np.repeat(m['exit_ema'][k:k+1,a-1:a+L-1],15,1)
    return t,trip(q,0,0,L*15)
_g=daily.get;daily.get=lambda p,rate=1.6:_g(p,1.6)
out=[]
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(one,pick):out.append(r);pickle.dump(out,open('one.pkl','wb'))
print('done',len(out))
