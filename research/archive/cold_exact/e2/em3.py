import em2
from em2 import *
def fine(f,st):
    """1m pseudo-candles from coarse HL bars (linear open-to-close; high kept as max(o,c))."""
    R=[]
    for r in json.load(open(f)):
        o,c=float(r['o']),float(r['c'])
        for k in range(st): 
            p=o+(c-o)*(k+1)/st; R.append((r['t']+k*60000,p,p,p,p))
    return R
HL={'ONDO':fine('hl/ONDO_5m_12-15.json',5),'XMR':fine('hl/XMR_15m_11-11.json',15),'LITH':fine('hl/LIT_15m_11-11.json',15)}
CC=[x for x in CASES if x[0]!='ONDO']+[('ONDO','12-22 00:21:50','12-22 01:04:37',.15614),('ONDO','12-22 06:17:50','12-22 09:30:21',.15628),('XMR','12-05 14:00:40','12-05 17:23:17',257.24),('XMR','12-05 23:13:59','12-06 01:25:29',254.95)]
def load2():
    for c,a,b,px in CC:
        k=(c,)
        if c in HL: R=HL[c]
        else: R,_=cand(c,ms(b));k=(c,R[0][0])
        if k not in Z: Z[k]=(np.array([r[0] for r in R]),np.array(R),{})
        yield c,ms(a),ms(b),px,Z[k]
em2.load=load2
if __name__=='__main__':
    res=[]
    G=[1,15,30,60,100,150,200,250,300,330,360,390,420,450,480,520,560,620,700]
    for i,s0 in enumerate(G):
        for s1 in G[i:]:
            e=ev2(s0,s1); cut=min(x[1] for x in e); bf=max(x[2] for x in e); res.append((bf-cut,s0,s1,cut,bf))
    res.sort()
    for r in res[:16]: print('gap %.4f spans %d %d min cut %.4f max before %.4f'%r)
    for s in (res[0][1:3],(300,390),(100,420),(360,360),(385,620),(480,480)):
        print(s); [print('   ',x[0],'%.4f %.4f %.4f'%x[1:]) for x in ev2(*s)]
