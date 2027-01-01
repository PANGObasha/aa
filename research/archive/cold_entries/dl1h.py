import sys,json,time,os
from base import *
from hl import info
coins=sorted({f['coin'] for f in fills if f['coin'][0]!='@'}|{'BTC'})
for c in coins:
    p=f'hl1h/{c}.json'
    if os.path.exists(p):continue
    r=info({"type":"candleSnapshot","req":{"coin":c,"interval":"1h","startTime":1780617600000,"endTime":CUT-3600000}}) 
    json.dump([x for x in r if x['t']<CUT],open(p,'w'));print(c,len(r),end=' ',flush=True);time.sleep(1)
