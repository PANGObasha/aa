import json,os,trips,datetime as D,ok,collections
d=json.load(open('../../inst.json'));d=d['data'] if isinstance(d,dict) else d
I={x['instId'][:-10]:x for x in d if x['instId'].endswith('-USDT-SWAP') and x['state']=='live'}
m,c=json.load(open('ctx.json'));px={a['name']:float(b['markPx']) for a,b in zip(m['universe'],c)};lev={a['name']:a['maxLeverage'] for a in m['universe']};dele={a['name'] for a in m['universe'] if a.get('isDelisted')}
F=collections.defaultdict(list)
for r in trips.load():F[r['coin']].append(r)
iso=lambda t:D.datetime.fromtimestamp(t/1e3,D.UTC).strftime('%Y-%m-%d %H:%M')
on=[];off=[]
for co,v in sorted(F.items(),key=lambda kv:-len(kv[1])):
    e=dict(coin=co,trips=len(v),net_profit_usd=round(sum(x['net'] for x in v),2),first_trip_utc=iso(v[0]['t']),last_trip_utc=iso(v[-1]['t']),hl_max_leverage=lev.get(co))
    if v[-1]['end'] is None:e['open_now']=True
    k=ok.okname(co);x=I.get(k)
    if x:
        mult=1000 if k!=co else 1;p=px[co]/mult;cv=float(x['ctVal'])*float(x['ctMult'] or 1)
        e.update(inst_id=x['instId'],contract_value=cv,contract_ccy=x['ctValCcy'],min_contracts=float(x['minSz']),lot_contracts=float(x['lotSz']),tick=float(x['tickSz']),price_used=p,min_order_usd=round(cv*float(x['minSz'])*p,4),max_leverage=float(x['lever']),okx_listed=iso(int(x['listTime'])))
        on.append(e)
    else:
        if co in dele:e['delisted_on_hyperliquid']=True
        off.append(e)
if __name__=='__main__':
    for e in on:print(e['coin'],e['trips'],round(e['net_profit_usd']),e['inst_id'],e['contract_value'],e['min_contracts'],e['min_order_usd'],e['max_leverage'],e['hl_max_leverage'],e['okx_listed'][:10],'age at first trip d',(D.datetime.fromisoformat(e['first_trip_utc'])-D.datetime.fromisoformat(e['okx_listed'])).days)
    print('OFF',[(e['coin'],e['trips'],round(e['net_profit_usd'])) for e in off],sum(e['trips'] for e in off),sum(e['net_profit_usd'] for e in off));print(len(on),sum(e['trips'] for e in on),sum(e['net_profit_usd'] for e in on))
