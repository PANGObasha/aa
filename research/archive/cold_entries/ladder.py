# pre-November fills by order: exact initial sizes, double-down factor, and spacing from position price
import datetime as dt,numpy as np
from collections import defaultdict
from base import *
U=lambda t:dt.datetime.fromtimestamp(t/1e3,dt.UTC).strftime('%m-%d %H:%M')
# reconstruct pos size & avg price before each fill; group per oid
pos={};O={};seq=[]
for f in fills:
    if f['coin'][0]=='@':continue
    c=f['coin'];s=float(f['startPosition']);q=float(f['sz']);p=float(f['px'])
    P=pos.get(c,(0,0.,0)); 
    avg=P[1] if s>0 else 0.
    o=O.get(f['oid'])
    if o is None:
        o=O[f['oid']]=dict(coin=c,t=f['time'],ty=typ(f),side=f['side'],psize=s,pp=avg,q=0.,cost=0.,taker=0,pnl=0.,t1=0); seq.append(o)
    o['q']+=q;o['cost']+=p*q;o['taker']+=f['crossed'];o['pnl']+=float(f['closedPnl']);o['t1']=f['time'];o['lim']=min(o.get('lim',9e99),p) if f['side']=='S' else max(o.get('lim',0),p)
    if f['side']=='B': avg=(avg*s+p*q)/(s+q); s+=q
    else: s-=q
    pos[c]=(s,avg if s>1e-9 else 0.)
if __name__=='__main__':
    print(len(seq))
    for k in (4,5,6):
        v=[o for o in seq if o['ty']==k and o['pp']>0]
        r=np.array([o['q']/o['psize'] for o in v]);d=np.array([1-o['lim']/o['pp'] for o in v])
        print(k,len(v),'qty/pos',np.percentile(r,[5,25,50,75,95]).round(3),'dist%',(100*np.percentile(d,[1,5,25,50,75,95,99])).round(2))
    bym=defaultdict(list)
    for o in seq:
        if o['ty'] in(4,):bym[U(o['t'])[:2]].append((o['q']/o['psize'],1-o['lim']/o['pp'],))
    for m,v in sorted(bym.items()):print(m,len(v),'q/p',np.percentile([x[0] for x in v],[10,50,90]).round(3),'d%',(100*np.percentile([x[1] for x in v],[1,10,50,90])).round(2))
    # initial sizes over time
    w=defaultdict(list)
    for o in seq:
        if o['ty']==0:w[U(o['t'])[:2]+('a' if U(o['t'])[3:5]<'16' else 'b')].append(o['q']*o['lim'])
    for m,v in sorted(w.items()):print(m,len(v),np.percentile(v,[5,25,50,75,95]).round(1))
