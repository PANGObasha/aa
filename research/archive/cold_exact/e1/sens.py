from full import *
def sc(k):
    n=ok=0
    for t,c,ty,px,q in UU:
        hit=False
        for dt in (0,150e3):
            sz,a,_=pos_at(c,t-dt)
            if sz<=0: continue
            B=raw(t)+.5;two=sum(pos_at(cc,t)[0]>0 for cc in POS)
            for nw in ((1,2) if two>1 else (1,)):
                for hr in (0,1):
                    for l in ladder(c,sz,a,B,t,hr,nw=nw,k=k):
                        hit|=abs(l[0]-px)<1e-9 and abs(l[1]-q)<=(step(c)*.01 if ty==4 else 1/px+step(c)*.5) and l[2]==ty
            if hit: break
        ok+=hit
    return ok
U={}
for x in json.load(open(D+'orders.json'))+json.load(open(H+'hist.json')):
    r=x['order'];ty=(r.get('cloid') or '______')[2:6]
    if ty in('0004','0005','0006'): U[r['oid']]=(r['timestamp'],r['coin'],int(ty),float(r['limitPx']),float(r['origSz']))
UU=sorted(U.values());print('base',sc(CFG),len(UU))
for key,vals in dict(s=(.01491,.014915,.014925,.01493),vw=(34.5,34.53,34.54,34.56,34.6),w=(5.83,5.836,5.837,5.839,5.84),n=(380,380.2,380.3,380.5,380.6,381),ddf=(1.3299,1.3301),r=(-.0958,-.09582,-.09584,-.0959)).items():
    print(key,[(v,sc(dict(CFG,**{key:v}))) for v in vals],flush=True)
