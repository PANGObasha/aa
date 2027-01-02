from ex import *
from bal import raw,H
from vol2 import feat
from trail import O as FO
import time
CFG=dict(s=.01492,vw=34.55,w=5.838,n=380.4,ddf=1.33,W=1.248,r=-.09583,iqp=.009668)
def ladder(c,sz,a,B,t,hr=0,k=CFG,nw=1,inflate=True):
    st=step(c);a=round(a,6-META[c]['szDecimals']) if sz else 0
    W=k['W']/nw;G=W*(1+k['r'])*1.01*B;a0=k['s']*(1+k['vw']*feat(c,t-hr*3600000,k['n'],math.ceil(k['n'])));out=[]
    tk=tick(a,c);sw=k['s']*k['w']
    def nxt(ps,pp):
        cost=ps*pp;px=round_dn(pp*(1-(a0+sw*cost/G)),tk)
        q=max(round_n(ps*k['ddf'],st),round_n(B*min(G/B,W)*k['iqp']/px,st),round_n(B*W*k['iqp']/px,st) if ps>=B*W*k['iqp']/px else ps)
        nc=cost+q*px
        if nc>G*1.01: return px,max(round_n((G-cost)/px,st),0),5
        return px,q,4
    ps,pp=sz,a
    for _ in range(9):
        if ps*pp/B>=W*(1+k['r'])-1e-12: break
        px,q,ty=nxt(ps,pp)
        if ty==4 and inflate:
            ps2=round(ps+q,8);pp2=(ps*pp+q*px)/ps2;x2=nxt(ps2,pp2)
            if x2[1]/ps2<k['ddf']*.25: q=round_n((G-ps*pp)/px,st);ty=6
        out.append((hl_buy(px,tk),q,ty));pp=pp*(ps/(ps+q))+px*(q/(ps+q));ps=round(ps+q,8)
        if ty!=4: break
    return out
if __name__=='__main__':
    U={}
    for x in json.load(open(D+'orders.json'))+json.load(open(H+'hist.json')):
        r=x['order'];ty=(r.get('cloid') or '______')[2:6]
        if ty in('0004','0005','0006'): U[r['oid']]=(r['timestamp'],r['coin'],int(ty),float(r['limitPx']),float(r['origSz']))
    res=Counter=__import__('collections').Counter();miss=[]
    for t,c,ty,px,q in sorted(U.values()):
        best=None
        for dt in (0,60e3,150e3,300e3):   # bot state may lag last fill
            sz,a,_=pos_at(c,t-dt)
            if sz<=0: continue
            B=raw(t)+.5;two=sum(pos_at(cc,t)[0]>0 for cc in POS)
            for nw in ((1,2) if two>1 else (1,)):
                for hr in (0,1):
                    for l in ladder(c,sz,a,B,t,hr,nw=nw):
                        e=(abs(l[0]-px)>1e-9)+2*(abs(l[1]-q)>(step(c)*.01 if ty==4 else max(step(c)*.01,1.0*B/B/px+step(c)*.5)))+4*(l[2]!=ty)
                        g=(e,abs(l[0]-px)/px*1e4,abs(l[1]/q-1)*1e4)
                        if best is None or g<best[0]: best=(g,l)
            if best and best[0][0]==0: break
        res[(ty,best[0][0] if best else 'nopos')]+=1
        if not best or best[0][0]: miss.append((ts(t),c,ty,px,q,best))
    print(res)
    for m in miss[:60]: print(m)
