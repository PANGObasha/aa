from core import *
from multiprocessing import Pool
from collections import defaultdict
pc=lambda x:f'{100*x:+.1f}%'
FF=.02/.0121;S500={'126':dict(INI=.02,CAP=.252,W0=.0763/FF,TP1=.0071/FF,UC=.252*.422),'full':dict(INI=.02,CAP=1.14*FF,W0=.0763/FF,TP1=.0071/FF,UC=.527*FF)}
def netf(T):return np.prod([1+x[3]-x[8] for x in T])-1
def job(a):
    mode,s,thr,sz=a;T,g,d=go(rnd(mode,s),mk(**S500[sz]) if sz else t15,thr);return a,g,d,len(T),netf(T),min(x[5] for x in T),[x[3] for x in T]
def show(n,T,g,d):
    G=np.array([x[3] for x in T]);print(f"{n:26} growth {pc(g)} after funding {pc(netf(T))} dd {pc(d)} trips {len(T)} win {np.mean(G>0):.1%} bp/trip {1e4*G.mean():.2f} worst trip {pc(G.min())} worst open {pc(min(x[5] for x in T))} full {sum(x[4]>1 for x in T)} adds {np.mean([x[6] for x in T]):.2f} in-market {sum(x[1]-x[0]+1 for x in T)/(N-S1):.0%}",flush=True)
print('coins',len(ok),'of',len(cs),'period',day(S1),day(N-1))
# self-check: runner equals the engineer's runs() on his own stretch and on ours
a0,_,_=go(rule,a=S0,b=S0+6000);b0=runs(base,.0195,S0,S0+6000);assert [x[:8] for x in a0]==b0[0]
R,g,d=go(rule);z=runs(base,.0195,S1-1,N);assert [x[:8] for x in R]==z[0] and abs(z[1]-g)<1e-12;print('self-check ok: same trips as sim3.runs')
show('RULE 15m',R,g,d)
for th in(5,10):show(f'RULE 15m {th}bp',*go(rule,thr=th*1e-4))
miss={cs[x[2]] for x in R if not np.isfinite(F1['c'][x[2]]).all()};print('1m missing for rule coins',miss)
R1={}
for th in(0,5,10):R1[th]=go(rule,t1,th*1e-4,True);show(f'RULE 1m {th}bp',*R1[th]);print('   1m holes in picked coins',{cs[x[2]] for x in R1[th][0] if not np.isfinite(F1['c'][x[2]]).all()})
for n,T in(('15m',R),('1m 5bp',R1[5][0])):
    print('==',n);by=defaultdict(list);bm=defaultdict(list)
    for x in T:by[cs[x[2]]].append(x[3]);bm[day(x[0])[:2]].append(x)
    for m,v in bm.items():
        e=np.r_[1,np.cumprod([1+x[3] for x in v])];pk=np.maximum.accumulate(e)[:-1];print(' month',m,pc(e[-1]-1),'trips',len(v),'dd',pc(min(e[i]*(1+x[5])/pk[i]-1 for i,x in enumerate(v))))
    tot=sum(x[3] for x in T);print(' per coin (trips, sum % equity)',[(c,len(v),round(100*sum(v),1)) for c,v in sorted(by.items(),key=lambda q:-sum(q[1]))],'sum',round(100*tot,1))
    s=sorted(T,key=lambda x:-x[3]);print(' without best 10 trips',pc(np.prod([1+x[3] for x in s[10:]])-1),'best 10 sum',pc(sum(x[3] for x in s[:10])))
    bc=max(by,key=lambda c:sum(by[c]));print(' without best coin',bc,pc(np.prod([1+x[3] for x in T if cs[x[2]]!=bc])-1),'(trips dropped); share',round(sum(by[bc])/tot,2))
    print(' worst trips',[(day(x[0]),cs[x[2]],pc(x[3]),'open',pc(x[5]),f'{(x[1]-x[0])/4:.0f}h','peak',round(x[4],2)) for x in sorted(T,key=lambda x:x[3])[:6]])
    print(' worst open',[(day(x[0]),cs[x[2]],pc(x[3]),'open',pc(x[5]),f'{(x[1]-x[0])/4:.0f}h','peak',round(x[4],2)) for x in sorted(T,key=lambda x:x[5])[:6]])
# trips bootstrap by entry day
D=defaultdict(list)
for x in R:D[x[0]//DAY].append(np.log1p(x[3]))
v=np.array([sum(D.get(q,[0])) for q in range(S1//DAY,N//DAY)]);rng=np.random.default_rng(0);print('growth by-day bootstrap 95%',[pc(np.expm1(q)) for q in np.percentile([rng.choice(v,len(v)).sum() for _ in range(10000)],[2.5,50,97.5])])
for sz in S500:
    for th in(0,5):show(f'$500 {sz} 15m {th}bp',*go(rule,mk(**S500[sz]),th*1e-4))
    show(f'$500 {sz} 1m 5bp',*go(rule,mk(**S500[sz],**ONE),5e-4,True))
inst={i['instId']:i for i in json.load(open('inst.json'))['data']};mn={}
for c in {cs[x[2]] for x in R}:
    i=inst[(c[1:] if c[0]=='k' and c[1:].isupper() else c)+'-USDT-SWAP'];mn[c]=float(i['ctVal'])*float(i['minSz'])*np.nanmedian(F['c'][cs.index(c)][S1:])
print('min order USD above 5:',{c:round(x,1) for c,x in mn.items() if x>5})
jobs=[(m,s,t,z) for m in MK_ for t,z in((0.,None),(5e-4,None),(1e-3,None),(0.,'126'),(0.,'full')) for s in range(200)]
with Pool(4) as p:J=p.map(job,jobs,chunksize=10)
ref={(0.,None):g,**{(t*1e-4,None):go(rule,thr=t*1e-4)[1] for t in(5,10)},**{(0.,z):go(rule,mk(**S500[z]))[1] for z in S500}}
Z=defaultdict(list)
for a,*r in J:Z[a[0],a[2],a[3]].append(r)
for (m,t,z),v in Z.items():
    G=np.array([x[0] for x in v]);r=min(ref.items(),key=lambda q:(q[0][1]!=z,abs(q[0][0]-t)))[1]
    print(f"{m:22} thr {t*1e4:.0f} size {z}: growth med {pc(np.median(G))} [p10 {pc(np.percentile(G,10))}, p90 {pc(np.percentile(G,90))}] after funding med {pc(np.median([x[3] for x in v]))} dd med {pc(np.median([x[1] for x in v]))} worst dd {pc(min(x[1] for x in v))} trips {np.mean([x[2] for x in v]):.0f} win {np.mean([y>0 for x in v for y in x[5]]):.1%} lost in {np.mean(G<0):.0%} | rule {pc(r)} at percentile {100*np.mean(G<r):.0f}")
# same count, holding time and peak size at random coin/time, no ladder
H=np.array([x[1]-x[0] for x in R]);P=np.array([x[4] for x in R]);O_,C_=F['o'],F['c'];rng=np.random.default_rng(0);out=[]
for _ in range(2000):
    k=rng.choice(ok,len(R));i=S1+(rng.random(len(R))*(N-S1-H)).astype(int);r=C_[k,i+H]/O_[k,i]-1;out.append(np.prod(1+np.nan_to_num(P*(r-2*MK)))-1)
print('random entry same hold/size: median',pc(np.median(out)),[pc(q) for q in np.percentile(out,[10,90])],'rule percentile',100*np.mean(np.array(out)<g))
import pickle;pickle.dump((cs,R,R1,S1),open(f"R_{os.environ.get('LIST','frozen')}.pkl",'wb'))
