"""Passivbot-like one-position simulation on 15m bars. Money in units of starting balance."""
from state import *; from cnd import *
MK=.0001;TK=.00045
P=dict(init=.0121,ddf=1.33,cap=1.14,top=1.248,sb=1.42,sk=.555,sw=7.63,tpa=1.352,tpb=-.71,trig=.755,ucut=.527,span=(480,480),ud=.021,T=.065,R=.04,mult=1.0)
_lr={};_em={};_lst={}
def LR(c,span=450):
    if c not in _lr:
        z=C(c);m=len(z)//4;hi=np.nanmax(np.nan_to_num(z[:m*4,1],nan=-1).reshape(m,4),1);lo=np.nanmin(np.where(np.isnan(z[:m*4,2]),1e18,z[:m*4,2]).reshape(m,4),1)
        x=np.where(hi>0,np.log(np.where(hi>0,hi,1)/np.where(hi>0,lo,1)),np.nan);a=2/(span+1);e=np.zeros(m);v=None
        for i in range(m):
            if x[i]==x[i]: v=x[i] if v is None else v+a*(x[i]-v)
            e[i]=v or 0
        _lr[c]=e*100
    return _lr[c]
def EMA(c,mn):
    if (c,mn) not in _em:
        z=C(c)[:,3];a=2/(mn/15+1);e=np.empty(len(z));v=None
        for i,x in enumerate(z):
            if x==x: v=x if v is None else v+a*(x-v)
            e[i]=np.nan if v is None else v
        _em[c,mn]=e.tolist()
    return _em[c,mn]
def L(c):
    if c not in _lst:_lst[c]=C(c).tolist()
    return _lst[c]
def sim(c,i0,px,cut='own',p=P,tend=None):
    """cut: own | none | ('stop',frac below avg when full) | ('time',hours since full) | ('cap',max WE, no cut). Returns dict."""
    z=L(c);lr=LR(c);m=p['mult'];bal=1.0;q=p['init']/px;avg=px;bal-=p['init']*(MK+TK)/2
    s0,s1=p['span'];es=[EMA(c,s) for s in {s0,s1,round((s0*s1)**.5)}]
    full=None;mx=lo_=None;worst=0;maxwe=p['init'];bars=0;cuts=0;toplast=False;path=[]
    capwe=cut[1] if cut[0]=='cap' else p['cap']
    ruin=False
    for i in range(i0+1,len(z)):
        if z[i][3]!=z[i][3]: continue
        o,hi,lo,cl=z[i]
        bars+=1;sp=p['sb']+p['sk']*lr[i//4-1];added=False
        while True:
            we=q*avg/bal
            if we>=capwe*.999: break
            g=avg*(1-(sp+p['sw']*we)/100)
            if lo>=g*(1-p.get('thr',0)): break
            g=min(g,o);n=p['ddf']*q
            if (we*bal+n*g)/bal>capwe*1.01: n=(capwe-we)*bal/g
            if cut[0]=='cap' and n*g<p['init']*bal*.5: break
            avg=(q*avg+n*g)/(q+n);q+=n;bal-=n*g*MK;added=True
        we=q*avg/bal;maxwe=max(maxwe,we)
        worst=min(worst,bal+q*(lo-avg)-1);path.append((i,bal+q*(lo-avg),bal+q*(cl-avg)))
        if bal+q*(lo*(1-.1)-avg)<=0: ruin=True;bal=0;q=0;break
        def sell(n,x,f):
            nonlocal bal,q
            n=min(n,q);bal+=n*(x-avg)-n*x*f;q-=n
        big=we>=p['trig'] and cut[0]!='cap'
        if big and full is None: full=i;mx=cl;lo_=cl
        if not big or cut=='noneTP' or p.get('tpf'):
            tp=avg*(1+max(p['tpa']+p['tpb']*min(we,p['top']),.1)/100)
            if (not added and hi>tp*(1+p.get('thr',0))) or (added and cl>=tp): sell(q,max(tp,o) if not added else tp,MK)
        if big and i>full and q*avg>1e-9:
            mx=max(mx,hi) if not added else cl;lo_=min(lo_,lo)
            if not toplast and hi>=lo_*1.02 and we<p['top']*.99:
                x=max(lo_*1.02,lo);n=(p['top']-we)*bal/x;avg=(q*avg+n*x)/(q+n);q+=n;bal-=n*x*TK;toplast=True
            if mx>avg*(1+p['T']) and cl<mx*(1-p['R']): sell(q,cl,TK)
            elif cut=='own':
                u=max(e[i-1] for e in es)*(1+p['ud'])
                if cl>=u:
                    sell(p['ucut']*bal/cl,cl,TK);cuts+=1;full=None;toplast=False
            elif cut[0]=='stop' and lo<=avg*(1-cut[1]): sell(q,min(o,avg*(1-cut[1])),TK);cuts+=1
            elif cut[0]=='time' and i-full>=cut[1]*4: sell(q,cl,TK);cuts+=1
        if q*avg<1e-9: break
    op=q*avg>1e-9
    if op: bal+=q*(cl-avg)
    return dict(c=c,i0=i0,i1=i,ret=bal-1,worst=worst,maxwe=maxwe,cuts=cuts,open=op,ruin=ruin,path=path)
def entries():
    O,_,_,_=build(); E=[]
    for o in O:
        if o['ty']==0 and o['pos']==0 and C(o['coin']) is not None:
            i=int((o['t']-S0)//BAR);z=C(o['coin'])
            if i>=len(z)-1 or not z[i,3]==z[i,3]: continue
            s=10**round(np.log10(o['px']/z[i,3])); E.append((o['t'],o['coin'],i,o['px']/s))
    return sorted(E)
if __name__=="__main__":
    # self-check: a falling then recovering toy market must add and then take profit
    import sys
    E=entries();print(len(E))
    R=[sim(c,i,x) for _,c,i,x in E]
    print("sum ret",sum(r['ret'] for r in R),"win",np.mean([r['ret']>0 for r in R]),"bars med",np.median([r['i1']-r['i0'] for r in R]),"maxwe>1:",[(d(S0+r['i0']*BAR),r['c'],round(r['ret'],4),round(r['worst'],3),r['cuts'],(r['i1']-r['i0'])//4) for r in R if r['maxwe']>1])
