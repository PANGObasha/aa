from ex import *
from bal import *
from vol2 import ew
def load1m(c):
    r=json.load(open(f'hl1m/{c}.json'));t0=r[0]['t'];n=(r[-1]['t']-t0)//60000+1;v=np.full(n,np.nan)
    for b in r: v[(b['t']-t0)//60000]=float(b['c'])
    for i in range(1,n):
        if np.isnan(v[i]): v[i]=v[i-1]
    return t0,v
M={c:load1m(c) for c in('TAO','NEAR','ZEC','LIT','PUMP','VVV')}
Q={}
for x in json.load(open(D+'orders.json'))+json.load(open(H+'hist.json')):
    r=x['order']
    if (r.get('cloid') or '______')[2:6]=='0000': 
        q=Q.setdefault(r['oid'],dict(t=r['timestamp'],c=r['coin'],p=float(r['limitPx']),st={}));q['st'][x['status']]=x['statusTimestamp']
I=[q for q in sorted(Q.values(),key=lambda q:q['t']) if q['c'] in M and q['t']>M[q['c']][0]+60000*600]
fo={}
for f in F: fo.setdefault(f['oid'],[]).append(f)
if __name__=='__main__':
    for oid,q in sorted(Q.items(),key=lambda z:z[1]['t']):
        if q in I:
            t0,v=M[q['c']];k=(q['t']-t0)//60000
            e=lambda n,d=0:ew(v[k-d-math.ceil(n):k-d],n)
            fl=fo.get(oid,[])
            print(ts(q['t']),q['c'],q['p'],'close',v[k-1],v[k],'px/close %.2fbps'%((q['p']/v[k]-1)*1e4),[round((q['p']/e(n)-1)*100,3) for n in (100,180,275,385,420,600)],{a:round((b-q['t'])/1e3) for a,b in q['st'].items() if a!='open'},'taker' if fl and fl[0]['crossed'] else 'maker' if fl else '-',ts(fl[0]['time'])[6:] if fl else '')
