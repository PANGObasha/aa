from bal import *
O=json.load(open(D+'orders.json'))+json.load(open(H+'hist.json'));u={}
for x in O:
    r=x['order']; 
    if (r.get('cloid') or '______')[2:6] in('0000',): u[r['oid']]=(r['timestamp'],r['coin'],float(r['limitPx']),float(r['origSz']))
iv_=[]
for t,c,p,q in sorted(u.values()):
    b=raw(t);h=step(c)/2; s,a,_=pos_at(c,t-1)
    l,hh=(q-h)*p/b,(q+h)*p/b; iv_.append((l,hh)); print(ts(t),c,p,q,'%.7f %.7f'%(l,hh))
