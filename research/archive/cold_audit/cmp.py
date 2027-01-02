import sys,pickle,numpy as np,time
sys.path.insert(0,'/home/user/aa/research')
import cold
from cold import *
E=pickle.load(open('eng.pkl','rb'));bars={c:a[:,[0,1,2,3,4,7]] for c,a in E['K'].items()}
m=prepare(bars);assert m['t0']==E['T0'];N=m['c'].shape[1];print('N',N,E['N'],len(bars));S0,MID=E['S0'],E['MID']
def say(n,r):
    T,g,d=r;c=sum(t[7]>0 for t in T);print(f"{n:42} growth {g:+.1%} dd {d:.1%} trips {len(T)} win {np.mean([t[3]>0 for t in T]):.1%} cuts {c} max size {max(t[4] for t in T):.2f} worst {min(t[5] for t in T):.1%} hold-bars {sum(t[1]-t[0]+1 for t in T)/(N-S0):.2f}",flush=True);return r
def overlap(A,B):
    a={(t[0],c) for t,c in A};b={(t[0],c) for t,c in B};return f'same entry bar+coin {len(a&b)} of {len(a)} / {len(b)}'
if __name__=='__main__':
    R=dict(RULE)
    mine=say('mine, text rules, OKX volume',simulate(m,R,S0,N))
    nm=lambda T,cs:[((t[0],t[1]),cs[t[2]]) for t in T]
    er=[x for x in E['cs']]
    A=[(t,m['coins'][t[2]]) for t in mine[0]];B=[(t,er[t[2]]) for t in E['To']];print(' vs sim3 OKX volume',overlap(A,B))
    c114={**R,'cap':1.14,'cut_share':.527/1.14}
    x=say('  cap 1.14',simulate(m,c114,S0,N));print('  ',overlap([(t,m['coins'][t[2]]) for t in x[0]],B))
    # engineer's coin choice (HL volume), my gate and trip
    pos={c:i for i,c in enumerate(m['coins'])}
    q=dict(m);q['best']=np.array([pos.get(er[k],0) for k in E['base']]);q['liquid']=np.ones_like(m['liquid'])
    x=say('sim3 coin choice, my gate+trip, 1.248',simulate(q,R,S0,N));B=[(t,er[t[2]]) for t in E['T']];print('  ',overlap([(t,m['coins'][t[2]]) for t in x[0]],B))
    x=say('sim3 coin choice, my gate+trip, 1.14',simulate(q,c114,S0,N));print('  ',overlap([(t,m['coins'][t[2]]) for t in x[0]],B))
    # same entries one by one: trip result by trip result
    d=[];
    for t in E['T']:
        k=pos[er[t[2]]];u=trip(m,k,t[0],N,c114);d.append((u[1]-t[1],1e4*(u[3]-t[3]),u[6]-t[6],t[3],u[3],t[4],u[4]))
    d=np.array(d);print('same entry bar: same exit',np.mean(d[:,0]==0),'net diff >0.5bp of equity',np.mean(abs(d[:,1])>.5),'sum eng',d[:,3].sum(),'sum mine',d[:,4].sum());
    for r in d[np.argsort(-abs(d[:,1]))[:8]]:print(r.round(3))
    ga=np.array([E['GOOD'][er.index(c)] for c in m['coins']]);lim=m['limit']/1.0195
    eg=np.array([E['DIST'][er.index(c)] for c in m['coins']]);mg=m['c']/lim-1;g=ga&np.isfinite(mg);print('gate distance diff bps median/99%',np.percentile(1e4*abs(eg-mg)[g],[50,99]))
    for n,kw in {'no fees/slip':dict(maker=0,taker=0,slip=0),'5bp through':dict(through=5e-4),'10bp through':dict(through=1e-3),'funding 1bp/8h':dict(funding=1e-4/32),'funding 3bp/8h':dict(funding=3e-4/32),'no cut':dict(cut=False)}.items():say(n,simulate(m,{**R,**kw},S0,N))
    for a,b,n in((S0,MID,'Feb-Jun'),(MID,N,'Jul-Nov1')):say('mine '+n,simulate(m,R,a,b))
    off=[simulate(m,R,S0+d,N)[1:] for d in range(0,960,48)];print('start offsets',np.round(off,2).tolist())
