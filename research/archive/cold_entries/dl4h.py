import sys,json,time,os
from base import *
from hl import info
os.makedirs('hl4h',exist_ok=True)
coins=sorted({f['coin'] for f in fills if f['coin'][0]!='@'}|{'BTC','ETH','SOL','XRP','FARTCOIN','SUI','LINK'})
for c in coins:
    p=f'hl4h/{c}.json'
    if os.path.exists(p):continue
    r=info({"type":"candleSnapshot","req":{"coin":c,"interval":"4h","startTime":1767225600000,"endTime":CUT-4*3600000}})
    json.dump([x for x in r if x['t']<CUT],open(p,'w'));print(c,len(r),end=' ',flush=True)
