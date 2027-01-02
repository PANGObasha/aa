import sys,json
sys.path.insert(0,'/home/user/aa/research')
from backtest import in_order
D='/home/user/aa/research/data/0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11/'
L='/tmp/claude-0/s/215243093013/scratchpad/live/'
F=json.load(open(L+'fills_all.json'))
