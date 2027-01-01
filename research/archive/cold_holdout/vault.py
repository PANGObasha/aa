# vault vs our copy on the same period; its own result at its prices and at OKX prices
from core import *
import pickle
from spac import P
from collections import defaultdict
pc=lambda x:f'{100*x:+.1f}%'
_,R,R1,_=pickle.load(open('R_frozen.pkl','rb'))
# --- coin pick at trip starts (hold.py definition)
VRa=np.argsort(np.argsort(-nz(VO(1440)),0),0);Y=np.where(VRa<15,nz(LR(180)),-1);top=Y.argmax(0)
q=t>=OLD;ixx=ix[q];w=who[q];tt=t[q];hit=top[ixx]==w;r3=np.array([(k>=0 and (Y[:,i]>Y[k,i]).sum()<3) for k,i in zip(w,ixx)])
LQ=MK_['random, gate+volume'];cnt=LQ[:,ixx].sum(0);rl=np.array([(k>=0 and LQ[k,i])/max(c,1) for k,i,c in zip(w,ixx,cnt)])
dy=tt//864e5;dd_=np.unique(dy);rng=np.random.default_rng(0);B_=[]
for _ in range(1000):
    s=np.concatenate([np.flatnonzero(dy==x) for x in rng.choice(dd_,len(dd_))])
    B_.append((hit[s].mean(),rl[s].mean(),hit[s].mean()-rl[s].mean()))
print('starts',len(w),'not in pre-Nov list',sum(w<0),'top1',hit.mean().round(3),'top3',r3.mean().round(3),'random liquid gate-passing',rl.mean().round(3),'random list',round(1/len(cs),3),'day-bootstrap 95% top1/random/diff',np.percentile(B_,[2.5,97.5],0).round(3).tolist())
new=defaultdict(int)
for o in seq:
    if o['ty'] in(0,1) and o['side']=='B' and o['psize']<1e-9 and o['t']>=OLD and o['coin'] not in cs:new[o['coin']]+=1
print('new coins',dict(new));mm=np.array([U(x)[:2] for x in tt])
for m in('11','12'):print(m,'n',(mm==m).sum(),'top1',hit[mm==m].mean().round(3),'top3',r3[mm==m].mean().round(3))
print('wallet coin: starts, recall, our top there',[(cs[k] if k>=0 else 'new',int((w==k).sum()),round(hit[w==k].mean(),2)) for k in sorted(set(w),key=lambda k:-(w==k).sum())[:16]])
ch=np.r_[True,w[1:]!=w[:-1]];print('coin changed starts',ch.sum(),hit[ch].mean().round(3),'same as previous',hit[~ch].mean().round(3))
# --- gate and spacing (050 break tests 2 and 4)
ds=[];E={}
for o in seq:
    if o['t']>=OLD and o['ty']==0 and o['psize']<1e-9 and o['coin'] in K:
        c=o['coin'];A=K[c];i=int((o['t']-A[0,0])//M)-1
        if c not in E:E[c]={s:emas(A[:,4],s) for s in(180,275,420)}
        ds.append(o['lim']/min(carry(E[c][s],A[:,4],i,(o['t']%M)/6e4,o['lim'],s) for s in E[c])-1)
ds=np.array(ds);print('gate n',len(ds),'above 2.15%',(ds>.0215).mean().round(3),'above 2.5%',(ds>.025).mean().round(3),'p50/90/95/98',(100*np.percentile(ds,[50,90,95,98])).round(2))
ema450={c:ema(HR[c][1],450) for c in HR};e=np.array([abs(d-.0871*r-A0-B0*ema450[c][i]) for tt_,c,i,r,d in P if tt_>=OLD])
print('spacing err bp n',len(e),np.percentile(1e4*e,[50,75,90]).round(1))
# --- what each holds
hw=np.full(N,-1);cur={}
ID=lambda c:cs.index(c) if c in cs else 900+sum(map(ord,c))
for o in seq:
    c=o['coin']
    if o['side']=='B':cur.setdefault(c,o['t'])
    elif abs(o['psize']-o['q'])<1e-6*max(1,o['psize']) and c in cur:hw[max(0,int((cur.pop(c)-T0)//M)):int((o['t1']-T0)//M)+1]=ID(c)
for c,a in cur.items():hw[int((a-T0)//M):]=ID(c)
for n,T in(('15m',R),('1m 5bp',R1[5][0])):
    hs=np.full(N,-1)
    for x in T:hs[x[0]:x[1]+1]=x[2]
    s=slice(S1,N);both=(hw[s]>=0)&(hs[s]>=0);eqq=both&(hw[s]==hs[s]);print(n,'same coin while both hold',(eqq.sum()/both.sum()).round(3),'chance',round(sum(((hw[s]==k)&both).sum()*((hs[s]==k)&both).sum() for k in range(len(cs)))/both.sum()**2,3),'share of wallet held time',(eqq.sum()/(hw[s]>=0).sum()).round(3),'wallet in market',(hw[s]>=0).mean().round(2),'ours',(hs[s]>=0).mean().round(2))
# --- vault money: NAV marked to 15m lows, flows removed; HL prices, then each fill clipped into OKX's range of that minute
from base import fills
led=[x for x in json.load(open('ledger.json')) if x['time']<CUT];print('ledger to',U(led[-1]['time']))
def flow(x):
    e=x['delta'];k=e['type']
    if k in('vaultCreate','vaultDeposit'):return float(e['usdc'])
    if k=='vaultWithdraw':return -float(e['netWithdrawnUsd'])-float(e.get('commission',0))
    return -float(e['usdc'])
fundg=json.load(open('/home/user/aa/research/data/'+'0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11'+'/funding.json'))
X15={};X1={}
def bars(c):
    d=c[1:] if c[0]=='k' and c[1:].isupper() else c
    if c not in X15:
        p=f'ok15/{d}.npy' if os.path.exists(f'ok15/{d}.npy') else f'ok15/{c}.npy'
        if os.path.exists(p):a=np.load(p);X15[c]={int(r[0]):r for r in a[a[:,0]>=OLD-864e5]}
        else:
            a=[];
            for iv,h in(('4h',16),('1h',4)):
                f=f'hl{iv}/{c}.json'
                if os.path.exists(f):a+=[(x['t']+z*M,*[float(x[k]) for k in 'ohlc']) for x in json.load(open(f)) for z in range(h)]
            X15[c]={int(r[0]):r for r in a}
        p=f'ok1/{d}.npy';X1[c]={int(r[0]):r for r in np.load(p)} if os.path.exists(p) else {}
    return X15[c]
on_okx=lambda c:os.path.exists(f'ok15/{c}.npy')
def vault(okx):
    ev=sorted([(x['time'],0,flow(x),None) for x in led]+[(x['time'],1,float(x['delta']['usdc']),None) for x in fundg if ':' not in x['delta']['coin'] and x['time']<CUT]+[(f['time'],2,i,f) for i,f in enumerate(fills) if f['coin'][0]!='@'],key=lambda e:(e[0],e[1],e[2] if e[1]==2 else 0))
    bal=0.;adj=0.;pos={};nav=pk=1.;peq=None;rows=[];by=defaultdict(float);dev=[];i=0;cl={}
    # opening state first, then bar by bar; PnL difference to HL prices is kept in adj
    def step(e,acc):
        nonlocal bal,adj
        t_,k,v,f=e
        if k<2:
            bal+=v
            if k==0:acc['fl']+=v
            return
        c=f['coin'];s=float(f['sz']);p=float(f['px']);fee=float(f['fee'])
        q_,a_,ao=pos.get(c,(0.,0.,0.));po=p
        if okx and t_>=OLD and bars(c) and on_okx(c):
            z=X1[c].get(t_//60000*60000,None)
            if z is None:z=X15[c].get(t_//M*M)
            if z is not None:
                sc=10**round(np.log10(p/z[4]));po=min(max(p,z[3]*sc),z[2]*sc);dev.append(1e4*(po/p-1)*(1 if f['side']=='B' else -1));
            fee=s*po*(TK if f['crossed'] else MK)
        if f['side']=='B':pos[c]=(q_+s,(a_*q_+s*p)/(q_+s),(ao*q_+s*po)/(q_+s));bal-=fee;pn=-fee
        else:
            pn=s*((po-ao) if okx else (p-a_))-fee;bal+=pn
            if q_-s<1e-9:pos.pop(c,None)
            else:pos[c]=(q_-s,a_,ao)
        if t_>=OLD:by[c]+=pn/max(acc['b0'],1)
        acc['lot'].append(c)
    acc=dict(fl=0.,b0=1,lot=[])
    while ev[i][0]<OLD:step(ev[i],acc);i+=1
    def mark(P,b,col):
        u=0
        for c,(q_,a_,ao) in P.items():
            x=bars(c).get(b) ;A=ao if okx else a_
            if x is None:miss.add(c);continue
            u+=q_*(x[col]*10**round(np.log10(A/x[col]))-A)
        return u
    miss=set();peq=bal+mark(pos,OLD-M,4);start=peq
    for b in range(OLD,CUT,M):
        acc=dict(fl=0.,b0=bal,lot=[]);st=dict(pos)
        while i<len(ev) and ev[i][0]<b+M:step(ev[i],acc);i+=1
        eq=bal+mark(pos,b,4);lo=min(eq,bal+mark(pos,b,3));base_=peq+max(acc['fl'],0)
        nl=nav*(1+(lo-peq-acc['fl'])/base_);nav*=1+(eq-peq-acc['fl'])/base_;pk=max(pk,nav);rows.append((b,nav,nl/pk-1,(lo-bal)/bal,sum(q_*a_ for q_,a_,_ in pos.values())/bal,max(pos,key=lambda c:pos[c][0]*pos[c][1]) if pos else ''));peq=eq
    return rows,by,dev,miss,start,peq
pv=json.load(open('/home/user/aa/research/data/0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11/portfolio.json'));pv=dict(pv)['allTime']['accountValueHistory'];print('account value (HL) near end',[(U(a),round(float(b))) for a,b in pv[-3:]])
V={}
for okx in(0,1):
    rows,by,dev,miss,s0,s1=vault(okx);V[okx]=rows;n=next(i for i,r in enumerate(rows) if r[0]>=1796083200000)
    print('VAULT',['HL prices','OKX prices+fees'][okx],'equity',round(s0),'->',round(s1),'return',pc(rows[-1][1]-1),'Nov',pc(rows[n-1][1]-1),'Dec',pc(rows[-1][1]/rows[n-1][1]-1),'max dd on lows',pc(min(r[2] for r in rows)),'worst open',pc(min(r[3] for r in rows)),'missing',miss)
    tot=sum(by.values());print('  sum realised % by coin',[(c,round(100*x,1)) for c,x in sorted(by.items(),key=lambda q:-q[1])],'LIT share',round(by['LIT']/tot,2),'sum',round(100*tot,1))
    if dev:dev=np.array(dev);print('  fills off OKX minute range:',(abs(dev)>.01).mean().round(3),'mean cost bp per fill',dev.mean().round(2))
# --- 4-5 December
L0,L1=1796342400000,1796601600000-M
print('OURS 15m 3-6 Dec');ov=[x for x in R if T0+x[1]*M>=L0 and T0+x[0]*M<L0+2*864e5]
for x in ov:print('  ',day(x[0]),day(x[1]),cs[x[2]],'net',pc(x[3]),'open',pc(x[5]),'peak',round(x[4],2),'adds',x[6],'eq',round(x[9],3))
print('OURS 1m 5bp')
for x in R1[5][0]:
    if T0+x[1]*M>=L0 and T0+x[0]*M<L0+2*864e5:print('  ',day(x[0]),day(x[1]),cs[x[2]],'net',pc(x[3]),'open',pc(x[5]),'peak',round(x[4],2),'adds',x[6],'eq',round(x[9],3))
print('VAULT orders');
for o in seq:
    if L0-6*36e5<=o['t']<L0+2*864e5:print('  ',U(o['t']),o['coin'],'type',o['ty'],o['side'],round(o['lim'],5),'usd',round(o['cost']),'pos',round(o['psize']*o['pp']),'pnl',round(o['pnl']))
for r in V[0]:
    if L0<=r[0]<L0+2*864e5 and (r[0]//M)%8==0:print('  nav',U(r[0]),round(r[1],4),'dd',pc(r[2]),'open',pc(r[3]),'exposure',round(r[4],2),r[5])
