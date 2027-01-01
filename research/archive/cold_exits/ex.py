from base import *; from hl import info
for c in ['IP','XMR','TON','CAKE','kBONK','kPEPE','kSHIB']:
    for iv,ms in(('1h',3600000),('4h',14400000)):
        r=info({"type":"candleSnapshot","req":{"coin":c,"interval":iv,"startTime":1768435200000,"endTime":CUT-1}})
        r=[x for x in r if x['t']<CUT]; json.dump([[x['t'],x['o'],x['h'],x['l'],x['c']] for x in r],open(f"extra/{c}_{iv}.json","w"));print(c,iv,len(r),r and r[0]['t'])
