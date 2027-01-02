from l import *
from hl import info
A="0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11"
import time
def pull(typ,out,key=lambda x:json.dumps(x,sort_keys=True)):
    seen={key(x) for x in out}; t=max([x['time'] for x in out] or [1769900000000])
    while 1:
        b=info({"type":typ,"user":A,"startTime":t}); new=[x for x in b if key(x) not in seen]
        if not new: break
        out+=new; seen|={key(x) for x in new}; t=b[-1]['time']
    return out
led=pull("userNonFundingLedgerUpdates",json.load(open('/tmp/claude-0/s/215243093013/scratchpad/c2/ledger.json')))
json.dump(led,open(L+'e2/ledger.json','w'))
fu=pull("userFunding",json.load(open(D+'funding.json')));json.dump(fu,open(L+'e2/funding.json','w'))
print(len(led),led[-1],len(fu),fu[-1])
for n,b in [("state",{"type":"clearinghouseState","user":A}),("oo",{"type":"frontendOpenOrders","user":A}),("orders",{"type":"historicalOrders","user":A}),("det",{"type":"vaultDetails","vaultAddress":A}),("port",{"type":"portfolio","user":A}),("fee",{"type":"userFees","user":A})]:
    r=info(b); json.dump(r,open(L+f'e2/{n}_{int(time.time())}.json','w')); print(n,json.dumps(r)[:1200])
