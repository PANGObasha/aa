import sys,json
sys.path.insert(0,'/home/user/aa/research');from hl import info
A="0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11";p='/tmp/claude-0/s/215243093013/scratchpad/'
out=json.load(open(p+'c2/ledger.json'));t=out[-1]['time']+1
while 1:
    b=info({"type":"userNonFundingLedgerUpdates","user":A,"startTime":t,"endTime":1798761600000});new=[x for x in b if x not in out[-3000:]]
    if not new:break
    out+=new;t=b[-1]['time']
    if len(b)<500:break
json.dump(out,open(p+'h2/ledger.json','w'));print(len(out))
