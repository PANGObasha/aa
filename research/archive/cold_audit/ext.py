# fetch the candles after a held coin's download ended, until no run is cut short
import years,calendar;from years import *
from daily import span,CUT
from concurrent.futures import ThreadPoolExecutor
m=setup();years.m=m;SP=years.SP=spans()
def gaps(a):
    v,y,s=a;T,_,_=simulate(m,VAR[v],*SP[y],None if s is None else np.random.default_rng(s));return {(m['coins'][t[2]],int(m['t0']+(t[1]-96)*BAR)) for t in T if t[8]=='no candles'}
if __name__=='__main__':
    with Pool(4) as p:G=set().union(*p.map(gaps,[(v,y,s) for v in VAR for y in SP for s in [None]]+[(v,y,s) for v in VAR if v.endswith(' 0bp') for y in SP for s in range(120)],8))
    f=set()
    for c,t in G:
        y,mo=map(int,time.strftime('%Y %m',time.gmtime(t/1e3)).split())
        for _ in range(7):
            f.add((c,y,mo));mo+=1;y,mo=(y+1,1) if mo>12 else (y,mo)
    f=[x for x in f if x[1]*100+x[2]<=202611 and not os.path.exists(f'p/{x[0]}.{x[1]}-{x[2]:02}.npy')]
    print(len(G),'cut short; months to fetch',len(f),flush=True)
    def one(x):
        c,y,mo=x;a=calendar.timegm((y,mo,1,0,0,0))*1000;b=min(calendar.timegm((y+mo//12,mo%12+1,1,0,0,0))*1000,CUT)
        np.save(f'p/{c}.{y}-{mo:02}.npy',np.array(span(c+'-USDT-SWAP','15m',a,b)))
    with ThreadPoolExecutor(12) as ex:list(ex.map(one,f))
    print('done')
