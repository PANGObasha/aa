from sim import *
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import t8
real={(t['t']):t for t in t8.tr}
E=entries();print("entries",len(E))
X=[]
for t,c,i,x in E:
    if t in real:
        r=sim(c,i,x); r.pop('path'); X.append((real[t],r))
rl=np.array([a['pnl'] for a,_ in X]);sm=np.array([b['ret'] for _,b in X])
print(len(X),"sum real/sim",rl.sum(),sm.sum(),"win sim",(sm>0).mean(),"corr",np.corrcoef(rl,sm)[0,1])
we=np.array([(a['we'],b['maxwe']) for a,b in X]);print("same ladder depth (we within 20%)",np.mean(abs(we[:,0]/we[:,1]-1)<.2)); ok=[a for a in X]
hr=np.array([((a['t2']-a['t'])/36e5,(b['i1']-b['i0'])/4) for a,b in X]);print("median hold h",np.median(hr,0),"p95",np.percentile(hr,95,0))
for a,b in X:
    if a['we']>1 or b['maxwe']>1: print(d(a['t']),a['c'],f"real we {a['we']:.2f} pnl {a['pnl']:+.3f} h {(a['t2']-a['t'])/36e5:.0f} | sim we {b['maxwe']:.2f} pnl {b['ret']:+.3f} h {(b['i1']-b['i0'])/4:.0f} worst {b['worst']:+.3f} cuts {b['cuts']} open {b['open']}")
