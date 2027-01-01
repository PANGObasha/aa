from base import *; from hl import info
out=[];t=1769900000000
while t<CUT:
    b=info({"type":"userNonFundingLedgerUpdates","user":A,"startTime":t,"endTime":CUT-1})
    b=[x for x in b if x['time']<CUT]; new=[x for x in b if x not in out[-3000:]]
    if not new: break
    out+=new; t=b[-1]['time']
    if len(b)<500: break
json.dump(out,open("ledger.json","w"))
from collections import Counter
print(len(out),Counter(x['delta']['type'] for x in out)); print(out[:2],out[-2:])
