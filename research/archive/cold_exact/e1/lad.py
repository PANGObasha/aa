from base import *
O=json.load(open(D+'orders.json'))
seen={}
for x in O:
    r=x['order'];cl=(r.get('cloid') or '______')[2:6]
    seen[r['oid']]=dict(t=r['timestamp'],coin=r['coin'],ty=cl,px=float(r['limitPx']),q=float(r['origSz']))
o=sorted(seen.values(),key=lambda r:r['t'])
# group grid orders into ladders: same coin, same position, consecutive within 5 min
g=[]
for r in o:
    if r['ty'] not in('0004','0005','0006'):continue
    s,a,pt=pos_at(r['coin'],r['t']); k=(r['coin'],s,round(a,8))
    if g and g[-1]['k']==k and r['t']-g[-1]['t0']<240e3 and all(abs(r['px']-z['px'])>1e-12 for z in g[-1]['o']): g[-1]['o'].append(r)
    else: g.append(dict(k=k,t0=r['t'],pt=pt,o=[r]))
if __name__=='__main__':
    print(len(g))
    for x in g[:12]+g[60:]:
        x['o'].sort(key=lambda r:-r['px']); print(ts(x['t0']),x['k'],[(r['ty'][3],r['px'],r['q'],round((r['t']-x['t0'])/1e3)) for r in x['o']])
