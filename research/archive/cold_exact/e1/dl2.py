import sys,json,time;sys.path.insert(0,'/home/user/aa/research')
from hl import info
A='0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11'
for k,b in dict(state=dict(type='clearinghouseState'),open=dict(type='frontendOpenOrders'),hist=dict(type='historicalOrders'),ledger=dict(type='userNonFundingLedgerUpdates',startTime=0)).items():
    r=info(dict(b,user=A)); json.dump(r,open(k+'.json','w')); print(k,len(r))
fu=[];t=0
while True:
    r=info(dict(type='userFunding',user=A,startTime=t)); 
    r=[x for x in r if x not in fu[-600:]]
    if not r: break
    fu+=r;t=r[-1]['time']
json.dump(fu,open('funding.json','w'));print(len(fu),fu[-1])
t=json.load(open('/tmp/claude-0/s/215243093013/scratchpad/live/fills_all.json'));t0=max(x['time'] for x in t)
json.dump(info(dict(type='userFillsByTime',user=A,startTime=t0+1)),open('newfills.json','w'))
