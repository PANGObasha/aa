import json,trips,collections
H={}
for p in('/home/user/aa/research/data/0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11/orders.json','ho.json'):
    for q in json.load(open(p)):
        if (q['order']['cloid'] or '')[2:6]=='0000':
            o=q['order'];H[o['oid']]=dict(coin=o['coin'],t=o['timestamp'],px=float(o['limitPx']),sz=float(o['origSz']))
P=sorted(H.values(),key=lambda x:x['t'])
