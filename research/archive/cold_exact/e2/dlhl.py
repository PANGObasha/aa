from l import *
from hl import info
import sys,datetime as dt
ms=lambda s:int(dt.datetime.strptime('2026-'+s,'%Y-%m-%d %H:%M').replace(tzinfo=dt.timezone.utc).timestamp()*1000)
for c,iv,a,b in [('XMR','15m','11-11 00:00','12-20 00:00'),('XMR','5m','12-15 00:00','12-31 00:00'),('ONDO','5m','12-15 00:00','12-31 00:00'),('VVV','15m','11-11 00:00','12-31 00:00'),('LIT','15m','11-11 00:00','12-31 00:00'),('ONDO','15m','11-11 00:00','12-31 00:00'),('IP','1h','06-06 00:00','07-02 00:00'),('XMR','1h','06-06 00:00','07-02 00:00')]:
    r=info({"type":"candleSnapshot","req":{"coin":c,"interval":iv,"startTime":ms(a),"endTime":ms(b)}})
    json.dump(r,open(f'hl/{c}_{iv}_{a[:5]}.json','w')); print(c,iv,len(r),r[0]['t'] if r else None)
