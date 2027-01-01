import sys,json
sys.path.insert(0,'/home/user/aa/research')
from backtest import in_order
A='0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11'
D='/home/user/aa/research/data/'+A+'/'
CUT=1793577600000  # 2026-11-02 UTC
fills=in_order([f for f in json.load(open(D+'fills.json')) if f['time']<CUT])
orders=json.load(open(D+'orders.json'))
typ=lambda o:int(o['cloid'][2:6],16) if o.get('cloid') else -1
