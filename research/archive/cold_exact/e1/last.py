from full import *
ok=n=0;bad=[]
U={}
for x in json.load(open(D+'orders.json'))+json.load(open(H+'hist.json')):
    r=x['order'];ty=(r.get('cloid') or '______')[2:6]
    if ty=='0000': U[r['oid']]=(r['timestamp'],r['coin'],float(r['limitPx']),float(r['origSz']))
for t,c,p,q in sorted(U.values()):
    st=step(c);f=lambda d:round_n((raw(t-1)+d)*1.248*.009668/p,st);n+=1
    h=any(abs(f(d)-q)<st*.01 for d in(0,.3,.6,1.0));ok+=h
    if not h: bad.append((ts(t),c,p,q,f(.5)))
print('initial qty exact',ok,n,bad)
m={}
for o in FO.values():
    if o['ty']=='0004' and o['s0']>0:
        k=time.strftime('%y-%m',time.gmtime(o['t']/1e3));a=m.setdefault(k,[0,0]);a[1]+=1;a[0]+=abs(round_n(o['s0']*1.33,step(o['c']))-o['q'])<step(o['c'])*.01
print('ddf exact by month',m)
print('trailing ddf lower bound',max((1.01*1.248*raw(o['t'])-o['c0'])/o['pmax']/o['s0'] for o in FO.values() if o['ty']=='0003' and o['t']>1790e9 ))
