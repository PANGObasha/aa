import cmpr; from cmpr import *
def PP(f=1,cap=None,**k):
    p=dict(P,init=P['init']*f,cap=P['cap']*f,top=P['top']*f,trig=P['trig']*f,ucut=P['ucut']*f,sw=P['sw']/f,tpb=P['tpb']/f)
    if cap: p.update(cap=cap*f,top=cap*f,trig=cap*f*.95,ucut=cap*f*.422,tpf=1)
    p.update(k);return p
F=.02/.0121
V={"own":('own',PP()),"own+TP when full":('own',PP(tpf=1)),"own+TP, sell all":('own',PP(tpf=1,ucut=9)),
"hold to TP":('noneTP',PP()),"own thr2bp":('own',PP(thr=.0002)),"own thr5bp":('own',PP(thr=.0005)),
"$6 cap .334+cut":('own',PP(1,.3339)),"$6 cap .75+cut":('own',PP(1,.7568)),
"$10 cap 23":('own',PP(F,.0277)),"$10 cap 54":('own',PP(F,.0637)),"$10 cap 126":('own',PP(F,.1461)),"$10 cap 295":('own',PP(F,.3339)),"$10 cap 687":('own',PP(F,.7568)),"$10 full 1032":('own',PP(F)),
"$10 cap 126 nocut":(('cap',.1461*F),PP(F)),"$10 cap 295 nocut":(('cap',.3339*F),PP(F)),
"$10 cap 126 5bp":('own',PP(F,.1461,thr=.0005)),"$10 cap 295 5bp":('own',PP(F,.3339,thr=.0005))}
def job(a):
    n,j=a;cut,p=V[n];T=[]
    for t,c,i,x in E:
        if j:
            z=L(c)
            if i+j>=len(z)-1 or z[i+j][3]!=z[i+j][3]: continue
            i+=j;x=z[i][3]
        T.append(sim(c,i,x,cut,p))
    T.sort(key=lambda r:r['i0']);return n,j,account(T),min(r['ret'] for r in T),min(r['worst'] for r in T)
if __name__=="__main__":
    J=[0,1,2,3,4,5,6,8,10,12,16,20,24,32,40,48,64,80,96,192];R={}
    with ProcessPoolExecutor() as ex:
        for n,j,a,w,m in ex.map(job,[(n,j) for n in V for j in J]): R.setdefault(n,[]).append((a,w,m))
    for n,v in R.items():
        q=lambda f:np.array([f(*x) for x in v]); g=q(lambda a,w,m:a[0]-1);D=q(lambda a,w,m:a[1])
        print(f"{n:22} real-entry {g[0]:+.0%}/DD {D[0]:.0%} | growth med {np.median(g):+.1%} [{np.percentile(g,10):+.0%},{np.percentile(g,90):+.0%}] H1 {np.median(q(lambda a,w,m:a[3])):+.1%} H2 {np.median(q(lambda a,w,m:a[4])):+.1%} loss in {np.mean(g<0):.0%} | DD med {np.median(D):.1%} p90 {np.percentile(D,10):.1%} worst {D.min():.1%} | worst trade {q(lambda a,w,m:w).min():.1%} worst open {q(lambda a,w,m:m).min():.1%}")
