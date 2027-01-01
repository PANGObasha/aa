import sys,json;sys.path.insert(0,"/home/user/aa/research")
from backtest import in_order
from collect import DATA
from vet import crypto
A="0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11"; CUT=1793577600000
def raw(n): return json.loads((DATA/A/f"{n}.json").read_text())
fills=in_order([f for f in crypto(raw("fills")) if f["time"]<CUT])
funding=[f for f in raw("funding") if f["time"]<CUT]
ty=lambda c:int(c[2:6],16) if c else -1
