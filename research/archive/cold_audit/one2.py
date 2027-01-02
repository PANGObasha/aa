import years,pickle;from years import *
import daily
from concurrent.futures import ThreadPoolExecutor
m=setup();years.m=m;A=VAR['cap126 cut 0bp'];N=m['c'].shape[1];rng=np.random.default_rng(5)
T=simulate(m,A,idx('2022-01-01'))[0];deep=[t for t in T if t[7]>0];rest=[t for t in T if not t[7]]
pick=[deep[i] for i in rng.choice(len(deep),min(70,len(deep)),replace=False)]+[rest[i] for i in rng.choice(len(rest),130,replace=False)]
print('all',len(T),'with cuts',len(deep),'bars',sum(t[1]-t[0] for t in pick),flush=True)
def one(t):
    k=t[2];a=t[0];c=m['coins'][k];t0=m['t0']+a*BAR;L=min(t[1]-a+1+48,N-a)
    r=np.array(daily.span(c+'-USDT-SWAP','1m',t0,t0+L*BAR));x=np.full((4,1,L*15),np.nan);j=((r[:,0]-t0)//60000).astype(int);x[:,0,j]=r[:,1:5].T
    q={n:x[i] for i,n in enumerate('ohlc')};q['reach']=np.repeat(m['reach'][k:k+1,a:a+L],15,1);q['exit_ema']=np.repeat(m['exit_ema'][k:k+1,a-1:a+L-1],15,1)
    return t,trip(q,0,0,L*15,{**A,'funding':A['funding']/15})
out=[]
with ThreadPoolExecutor(12) as ex:
    for r in ex.map(one,pick):out.append(r);pickle.dump(out,open('one2.pkl','wb'))
print('done',len(out))
