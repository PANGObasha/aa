import json,sys,time,math
from collections import defaultdict
sys.path.insert(0,'/home/user/aa/research')
from backtest import in_order
L='/tmp/claude-0/s/215243093013/scratchpad/live/'
D='/home/user/aa/research/data/0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11/'
F=in_order(json.load(open(L+'fills_all.json')))
META={m['name']:m for m in (lambda x:x['universe'] if isinstance(x,dict) else x)(json.load(open(L+'hl_meta.json')))}
def step(c): return 10.0**-META[c]['szDecimals']
def tick(px,c):
    # ccxt hyperliquid market price precision (from 5 sig figs / 6-szDecimals) -> effective price grid
    d=6-META[c]['szDecimals']; sig=4-math.floor(math.log10(px)); return 10.0**-min(d,sig)
def ts(t): return time.strftime('%m-%d %H:%M:%S',time.gmtime(t/1e3))
# position path: list per coin of (time, size, avg)
POS=defaultdict(list)
_s=defaultdict(float);_c=defaultdict(float)
for f in F:
    c=f['coin'];q=float(f['sz']);p=float(f['px']);sp=float(f['startPosition'])
    if abs(sp)<1e-9: _s[c]=0;_c[c]=0
    if f['side']=='B': _c[c]+=q*p;_s[c]+=q
    else:
        if _s[c]>1e-12: _c[c]*=max(0,(_s[c]-q))/_s[c]
        _s[c]-=q
    if abs(_s[c])<1e-9:_s[c]=0;_c[c]=0
    POS[c].append((f['time'],_s[c],_c[c]/_s[c] if _s[c] else 0,sp))
def pos_at(c,t):
    import bisect
    a=POS[c];i=bisect.bisect_right(a,(t,1e18))-1
    return (a[i][1],a[i][2],a[i][0]) if i>=0 else (0,0,0)
