# same rule, decisions at 15m closes, trips replayed on 1m candles fetched on demand
import years,threading,gc;from years import *
import daily
from concurrent.futures import ThreadPoolExecutor
import queue
if __name__=='__main__':
    m=setup();years.m=m;SP=spans();N=m['c'].shape[1];B=300;CUTms=daily.CUT
    pool=ThreadPoolExecutor(12);locks={};G=threading.Lock()
    def block(c,b):
        p=f'om/{c}.{b}.npy'
        with G:lk=locks.setdefault((c,b),threading.Lock())
        with lk:
            if os.path.exists(p):return np.load(p)
            a=b*B*60000;r=daily.get(f'market/history-candles?instId={c}-USDT-SWAP&bar=1m&limit=300&after={min(a+B*60000,CUTms)}')['data'];x=np.full((4,B),np.nan)
            for z in r:
                j=(int(z[0])-a)//60000
                if 0<=j<B:x[:,j]=[float(v) for v in z[1:5]]
            np.save(p,x.astype('f8'));return x
    def trip1(k,i,end,p):
        c=m['coins'][k];t0=m['t0']//60000+i*15;L=1
        while True:
            b0=t0//B;X=np.concatenate(list(pool.map(lambda b:block(c,b),[b for b in range(b0,b0+L) if b*B*60000<CUTms])),1)[:,t0-b0*B:]
            n=min(X.shape[1]//15,end-i);X=X[:,:n*15]
            q=dict(zip('ohlc',X[:,None]));q['reach']=np.repeat(m['reach'][k:k+1,i:i+n],15,1);q['exit_ema']=np.repeat(m['exit_ema'][k:k+1,i-1:i+n-1],15,1)
            if n and np.isfinite(X[0,0]):
                u=trip(q,0,0,n*15,{**p,'funding':p['funding']/15})
                if u[8]!='end' or n>=end-i:return (i,i+u[1]//15,k,*u[3:])
            elif n:return (i,i,k,0.,0.,0.,0,0,'hole')
            L=L*2 if L<8 else L+8
    def sim(v,s,e):
        p=VAR[v];i=s;eq=pk=1.;dd=0;T=[]
        while i<e-1:
            k=m['best'][i];o=m['o'][k,i+1]
            if not(m['liquid'][k,i] and m['c'][k,i]<=m['limit'][k,i] and o<=m['limit'][k,i] and m['reach'][k,i+1]>0):i+=1;continue
            t=trip1(k,i+1,e,p);T.append(t);dd=max(dd,1-eq*(1+t[5])/pk);eq*=1+t[3];pk=max(pk,eq);i=t[1]
            if eq<=0:break
        return T,eq-1,dd
    R={};MODE=sys.argv.pop(1);import need
    b=load();x=np.full((3,)+m['c'].shape,np.nan)
    for k,c in enumerate(m['coins']):a=b[c];x[:,k,((a[:,0]-m['t0'])//BAR).astype(int)]=a[:,[2,3,5]].T
    del b;vol=np.nan_to_num(ema(x[2],per_bar(1440)))*(m['reach']>0);sp=np.nan_to_num(ema(np.log(x[0]/x[1]),per_bar(180)));del x
    vf={f[:-5] for f in os.listdir('/home/user/aa/research/data/okx_15m_wide')}-{'USELESS','MON','PONS'};LQ=np.zeros_like(m['liquid']);BS=np.zeros_like(m['best'])
    for y,(s,e) in SP.items():
        if y=='2026*':continue
        d=(m['t0']+s*BAR-need.D0)//need.DAY;tot=need.V[:,max(0,d-180):d].sum(1);names={need.cs[j] for j in np.argsort(-tot)[:40]} if MODE=='frozen' else vf
        v=vol[:,s:e]*np.array([c in names for c in m['coins']])[:,None];l=(np.argsort(np.argsort(-v,0,'stable'),0)<15)&(v>0);LQ[:,s:e]=l;BS[s:e]=np.where(l,sp[:,s:e],-1).argmax(0)
    m['liquid'],m['best']=LQ,BS;del vol,sp,LQ;gc.collect()
    def go(a):
        v,y=a;T,g,d=sim(v,*SP[y]);R[a]=(T,g,d);w=min(T,key=lambda t:t[5]);w15=simulate(m,VAR[v],*SP[y])
        print(f"{v:24} {y:5} 1m: {g:+.1%} dd {d:.0%} n={len(T)} win {np.mean([t[3]>0 for t in T]):.1%} worst open {w[5]:+.1%} {m['coins'][w[2]]} {str(np.datetime64(m['t0']+w[0]*BAR,'ms'))[:10]} worst trip {min(t[3] for t in T):+.1%} longest {max(t[1]-t[0]+1 for t in T)/96:.1f}d holes {sum(t[8]=='hole' for t in T)} | 15m: {w15[1]:+.1%} dd {w15[2]:.0%}",flush=True)
        pickle.dump(R,open('min1_'+MODE+'.pkl','wb'))
    Y=[y for y in SP if y!='2026*' and (MODE=='frozen' or y[0]=='F')]
    for v in sys.argv[1:]:
        with ThreadPoolExecutor(5) as ex:list(ex.map(go,[(v,y) for y in Y]))
    print('done')
