"""Trailing-close state on each spell with we >= .755: (max/avg-1, retrace) at the exit and before it."""
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from w import *
import glob,numpy as np,bisect
def hl(f,step): return [(r['t'],float(r['o']),float(r['h']),float(r['l']),float(r['c'])) for r in json.load(open(f))],step
def ok(f): return [tuple(map(float,r[:5])) for r in json.load(open(f))],60000
SRC={}
for f in glob.glob('ok/*.json'): SRC.setdefault(f[3:].split('_')[0],[]).append(ok(f))
for c in('VVV','ONDO','LIT','NEAR','ZEC'): SRC.setdefault(c,[]).append(ok(f'/home/user/aa/research/data/okx/{c}.json'))
SRC.setdefault('XMR',[]).append(hl('hl/XMR_15m_11-11.json',900000))
SRC.setdefault('IP',[]).append(hl('hl/IP_1h_06-06.json',3600000))
def cand(c,t):
    for R,s in SRC.get(c,[]):
        if R[0][0]<=t<=R[-1][0]: return R,s
    return None,0
def segs():
    for s in S:
        for i,o in enumerate(s):
            if o['we2']<.755: continue
            n=s[i+1] if i+1<len(s) else None
            yield s,o,n
if __name__=='__main__':
    for s,o,n in segs():
        if n is None: continue
        av=(o['pos']*o['avg']+o['n'])/(o['pos']+o['q']) if o['side']=='B' else o['avg']
        R,st=cand(o['coin'],o['t'])
        head=f"{o['coin']} {T(o['t2'])[:14]}->{T(n['t'])[:14]} we {o['we2']:.3f} ends {n['ty'] or 'none'} {100*(n['px0']/av-1):+.2f}%"
        if not R: print(head,'NO CANDLES'); continue
        M=0;m=0;pr=[];
        rows=[r for r in R if r[0]>o['t2'] and r[0]+st<=n['t']+ (0 if st==60000 else st)]
        for t,_,h,l,c in rows:
            if h>M: M=h;m=c
            else: m=min(m,l)
            pr.append((100*(M/av-1),100*(1-m/M),t))
        if not pr: print(head,'-'); continue
        # no-fire frontier
        bes=[max([p[1] for p in pr[:-2] if p[0]>=x] or [0]) for x in (-5,-2,-1,-.5,0,.5,1,1.5,2,3,4,5)]
        print(head,'| at end max %+.2f%% retr %.2f%%'%pr[-1][:2],'| before: max retr with max>=x',' '.join('%g:%.2f'%(x,b) for x,b in zip((-5,-2,-1,-.5,0,.5,1,1.5,2,3,4,5),bes) if b))
