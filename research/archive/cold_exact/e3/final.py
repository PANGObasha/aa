import json,collections,numpy as np,pairs,trips
# evidence of absence: recent (exact+modelled) and June-Nov
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    import neg2,sys;sys.argv=['x','1h'];import hist
E0=pairs.F
rows=collections.defaultdict(dict)
for i,c in enumerate(neg2.allc):
    b=neg2.beat[:,i]
    if b.sum():rows[c].update(picks_12nov_2jan_it_should_have_won=int(b.sum()),of_those_ready_to_buy=int((b&(neg2.E[:,i]<.002)).sum()),first_seen=pairs.iso(neg2.t[b][0]),last_seen=pairs.iso(neg2.t[b][-1]))
for j,c in enumerate(hist.C):
    b=hist.B[j]
    if b.sum():
        rows[c]['picks_jun_to_11nov_it_should_have_won']=int(b.sum())
        rows[c].setdefault('last_seen',pairs.iso(hist.t[b][-1]));rows[c]['first_seen']=pairs.iso(hist.t[b][0])
ne=[]
for c,x in rows.items():
    if c in E0:continue
    n=x.get('picks_12nov_2jan_it_should_have_won',0)+x.get('picks_jun_to_11nov_it_should_have_won',0)
    e=dict(coin=c,trips=0,net_profit_usd=0,first_trip_utc=None,last_trip_utc=None,**x,evidence='strong' if n>=8 else 'weak')
    k=pairs.ok.okname(c);o=pairs.I.get(k)
    if o:
        p=pairs.px[c]/(1000 if k!=c else 1);cv=float(o['ctVal'])*float(o['ctMult'] or 1)
        e.update(inst_id=o['instId'],contract_value=cv,min_contracts=float(o['minSz']),min_order_usd=round(cv*float(o['minSz'])*p,4),max_leverage=float(o['lever']))
    ne.append((n,e))
ne=[e for n,e in sorted(ne,key=lambda x:-x[0])]
J=json.dumps(dict(as_of='2027-01-02; OKX instrument list saved 2027-01-01 15:32 UTC, prices are Hyperliquid marks of 2027-01-02',traded_on_okx=pairs.on,traded_not_on_okx=pairs.off,never_entered_though_ranked_first=ne),indent=1)
open('pairs.json','w').write(J)
assert sum(e['trips'] for e in pairs.on+pairs.off)==len(trips.load())
print(len(pairs.on),len(pairs.off),len(ne),[(e['coin'],e['evidence']) for e in ne])
