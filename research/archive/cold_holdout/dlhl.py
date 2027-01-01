# HL 4h candles for every perp (volume rank), 1h for listed coins that OKX lacks
import sys,json,os
sys.path.insert(0,'/home/user/aa/research')
from hl import info
os.chdir('/tmp/claude-0/s/215243093013/scratchpad/h2')
S=1789430400000;E=1798761600000 # 2026-09-15 .. 2027-01-01
uni=[x['name'] for x in info({"type":"meta"})["universe"]];json.dump(uni,open('uni.json','w'));print(len(uni),flush=True)
old=[f[:-5] for f in os.listdir('../c1/hl4h')]
def go(c,iv):
    p=f"hl{iv}/{c}.json"
    if os.path.exists(p):return
    r=info({"type":"candleSnapshot","req":{"coin":c,"interval":iv,"startTime":S,"endTime":E-1}});json.dump([x for x in r if x['t']<E],open(p,'w'));print(c,iv,len(r),end=' ',flush=True)
have={f[:-5] for f in os.listdir('/home/user/aa/research/data/okx_15m_wide')}
for c in old:go(c,'4h')
for c in old:
    if c not in have:go(c,'1h')
for c in uni:go(c,'4h')
print('DONE')
