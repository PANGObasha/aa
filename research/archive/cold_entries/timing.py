# while the wallet is flat at a 15m close: does the rule call a buy, and does the wallet buy that coin in the next bar?
from pick3 import *
pos=set();flat=np.ones(N,bool);cur={};iv=[]
for o in seq:
    c=o['coin']
    if o['side']=='B':cur.setdefault(c,o['t'])
    elif abs(o['psize']-o['q'])<1e-6*max(1,o['psize']) and c in cur:iv.append((cur.pop(c),o['t1']))
for c,a in cur.items():iv.append((a,CUT))
for a,b in iv:flat[max(0,int((a-T0)//M)):max(0,int((b-T0)//M))]=False
# flat[i]: nobody held at the end of bar i
S0=18*96;X=LR(240);V=VO(1440);VR=np.argsort(np.argsort(-nz(V),0),0);D=cl/LOW()-1
buy={};
for a,k,_ in I:buy.setdefault(int((a-T0)//M),[]).append(k)
bars=[i for i in range(S0,N-2) if flat[i]];mid=(SP-T0)//M
print('flat closes',len(bars),'share of time',len(bars)/(N-S0))
for name,g,keep in(('rule gate 2%',.02,18),('gate 2.25%',.0225,18),('gate 2.5%',.025,18),('no gate',9,18)):
    for lab,ok in(('Feb-Jun',lambda i:i<mid),('Jul-Nov1',lambda i:i>=mid)):
        sig=hit=anyb=quiet=quietb=0
        for i in bars:
            if not ok(i):continue
            b=buy.get(i+1,[])
            m=(VR[:,i]<keep)&(D[:,i]<=g)
            if m.any():
                k=np.where(m,nz(X[:,i]),-1).argmax();sig+=1;hit+=k in b;anyb+=bool(b)
            else:quiet+=1;quietb+=bool(b)
        print(name,lab,'signals',sig,'same coin next 15m',round(hit/max(sig,1),2),'any buy next 15m',round(anyb/max(sig,1),2),'| no-signal bars',quiet,'bought anyway',round(quietb/max(quiet,1),2),'recall of buys',round(anyb/(anyb+quietb),2))
