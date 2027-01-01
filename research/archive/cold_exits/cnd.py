import json,os,numpy as np
from collect import DATA
from functools import lru_cache
S0=1768435200000;BAR=900000
@lru_cache(None)
def C(c):
    e=os.path.join(os.path.dirname(os.path.abspath(__file__)),"extra",c+"_1h.json")
    if os.path.exists(e):  # not on OKX: Hyperliquid 1h bars (4h before June) repeated as 15m bars
        z=np.full((27936,4),np.nan)
        for iv,k in (("4h",16),("1h",4)):
            for y in json.load(open(e.replace("1h",iv))):
                j=int((y[0]-S0)//BAR)
                if j>=0: z[j:j+k]=[float(v) for v in y[1:5]]
        return z
    c=c[1:] if c[0]=='k' and c[1:].isupper() else c
    p=DATA/"okx_15m_wide"/f"{c}.json"
    if not p.exists(): return None
    r=np.array([[float(x) for x in y[:5]] for y in json.loads(p.read_text())]); r=r[r[:,0]<1793577600000]
    if len(r)<10: return None
    n=int((r[-1,0]-S0)//BAR)+1; z=np.full((n,4),np.nan); z[((r[:,0]-S0)//BAR).astype(int)]=r[:,1:5]
    return z   # o h l c, index (t-S0)//BAR ; nan where missing
