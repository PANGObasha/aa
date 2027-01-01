from sim import *; import sys
from concurrent.futures import ProcessPoolExecutor
RULES=dict(own='own',own_all=('ownall',),none_trail='none',none_tp='noneTP',stop8=('stop',.08),stop12=('stop',.12),stop16=('stop',.16),stop20=('stop',.20),t12=('time',12),t24=('time',24),t48=('time',48),t96=('time',96),cap334=('cap',.3339),cap146=('cap',.1461),cap064=('cap',.0637))
SP=int((1782864000000-S0)//BAR)
def account(T):
    """T: trips sorted by start; one slot; compound."""
    nav=1;pk=1;dd=0;free=-1;n=0;seg={0:1,1:1}
    for r in T:
        if r['i0']<free: continue
        for i,lo,cl in r['path']: dd=min(dd,nav*lo/pk-1); pk=max(pk,nav*cl)
        g=1+r['ret'];nav*=g;pk=max(pk,nav);free=r['i1'];n+=1;seg[r['i0']>=SP]*=g
    return nav,dd,n,seg[0]-1,seg[1]-1
def job(a):
    name,jit=a;cut=RULES[name];p=P
    if name=='own_all': cut='own';p=dict(P,ucut=9)
    T=[]
    for t,c,i,x in E:
        if jit:
            z=L(c)
            if i+jit>=len(z)-1 or z[i+jit][3]!=z[i+jit][3]: continue
            i+=jit;x=z[i][3]
        T.append(sim(c,i,x,cut,p))
    T.sort(key=lambda r:r['i0']);acc=account(T)
    full=[r for r in T if r['maxwe']>1]
    return name,jit,acc,dict(n=len(T),s0=sum(r['ret'] for r in T if r['i0']<SP),s1=sum(r['ret'] for r in T if r['i0']>=SP),worst=min(r['ret'] for r in T),mtm=min(r['worst'] for r in T),neg=sum(r['ret']<0 for r in T),open=sum(r['open'] for r in T),ruin=sum(r['ruin'] for r in T),hmax=max(r['i1']-r['i0'] for r in T)/96,nf=len(full),fs=sum(r['ret'] for r in full))
E=entries()
if __name__=="__main__":
    jits=[int(x) for x in sys.argv[1].split(',')]
    res={}
    with ProcessPoolExecutor() as ex:
        for name,j,acc,s in ex.map(job,[(n,j) for j in jits for n in RULES]): res.setdefault(name,[]).append((j,acc,s))
    json.dump(res,open(f"cmp_{len(jits)}.json","w"),default=float)
    for n,v in res.items():
        m=lambda f:np.median([f(a,s) for _,a,s in v]);w=lambda f:min(f(a,s) for _,a,s in v)
        print(f"{n:10} acct x{m(lambda a,s:a[0]):.2f} (H1 {m(lambda a,s:a[3]):+.0%} H2 {m(lambda a,s:a[4]):+.0%}) min x{w(lambda a,s:a[0]):.2f} DD med {m(lambda a,s:a[1]):.0%} worst {w(lambda a,s:a[1]):.0%} trades {m(lambda a,s:a[2]):.0f} | indep sum {m(lambda a,s:s['s0']):+.2f}/{m(lambda a,s:s['s1']):+.2f} worst trade {w(lambda a,s:s['worst']):+.0%} worst mtm {w(lambda a,s:s['mtm']):+.0%} losers {m(lambda a,s:s['neg']):.0f} full {m(lambda a,s:s['nf']):.0f} sumfull {m(lambda a,s:s['fs']):+.2f} open {m(lambda a,s:s['open']):.0f} ruin {sum(s['ruin'] for _,_,s in v)} maxdays {max(s['hmax'] for _,_,s in v):.0f}")
    base={j:a for j,a,_ in res['own']}
    print("paired vs own (log account growth; DD), jitters",len(base))
    for n,v in res.items():
        g=np.array([np.log(a[0]/base[j][0]) for j,a,_ in v]);q=np.array([a[1]-base[j][1] for j,a,_ in v])
        print(f"{n:10} growth median {np.exp(np.median(g))-1:+.1%} better in {np.mean(g>0):.0%}; DD diff median {np.median(q):+.1%} shallower in {np.mean(q>0):.0%}")
