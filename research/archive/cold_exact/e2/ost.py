from st import *
from hl import info
A="0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11"
for o in O:
    if o['ty'] in('0008','0009'):
        r=info({"type":"orderStatus","user":A,"oid":o['oid']})
        x=r.get('order',{}).get('order',{})
        ff=[f for f in fills if f['oid']==o['oid']]
        print(T(o['t']),o['ty'],o['coin'],'filled',round(o['q'],4),'first/last px',ff[0]['px'],ff[-1]['px'],'| ',r.get('status'),x.get('limitPx'),x.get('origSz'),x.get('sz'),x.get('tif'),x.get('orderType'),T(x['timestamp']) if x else '',r.get('order',{}).get('status'),T(r['order']['statusTimestamp']) if x else '')
