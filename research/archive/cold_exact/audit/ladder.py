# independent recompute of the wallet's ladder and take-profit orders, parameters only from config.toml
import json,tomllib,math,bisect,time,os,sys
from collections import defaultdict,Counter
L='/tmp/claude-0/s/215243093013/scratchpad/live/'
C=tomllib.load(open('/home/user/aa/live/config.toml','rb'));E=C['entry'];X=C['exit'];WEL=1.248
WEL=float(sys.argv[1]) if len(sys.argv)>1 else WEL
M=json.load(open(L+'hl_meta.json'));M=M if isinstance(M,dict) else {'universe':M};SZ={m['name']:m['szDecimals'] for m in M['universe']} if 'universe' in M else {k:v['szDecimals'] for k,v in M.items()}
F={f['tid']:f for f in json.load(open(L+'fills_all.json'))+json.load(open(L+'e1/newfills.json'))}.values()
# order: by time, inside one ms chained by startPosition
by=defaultdict(lambda:defaultdict(list))
for f in F: by[f['coin']][f['time']].append(f)
P={}
for c,tt in by.items():
    s=a=0.;out=[]
    for t in sorted(tt):
        r=list(tt[t])
        while r:
            i=min(range(len(r)),key=lambda i:abs(float(r[i]['startPosition'])-s));f=r.pop(i)
            s=float(f['startPosition']);q=float(f['sz']);p=float(f['px'])
            if f['side']=='B': a=(a*s+p*q)/(s+q);s+=q
            else: s-=q
            s=round(s,8)
            if s==0:a=0.
        out.append((t,s,a))
    P[c]=out
def pos(c,t):
    i=bisect.bisect_right(P[c],(t,9e18))-1
    return P[c][i] if i>=0 else (0,0.,0.)
ev=[(f['time'],float(f['closedPnl'])-float(f['fee'])) for f in F]
ev+=[(x['time'],float(x['delta']['usdc'])) for x in json.load(open(L+'e1/funding.json'))]
for x in json.load(open(L+'e1/ledger.json')):
    d=x['delta'];ev.append((x['time'],-float(d['requestedUsd']) if d['type']=='vaultWithdraw' else float(d['usdc'])*(-1 if d['type']=='vaultDistribution' else 1)))
ev.sort();T=[e[0] for e in ev];cu=[0.]
for e in ev:cu.append(cu[-1]+e[1])
st=json.load(open(L+'e1/state.json'));B0=float(st['marginSummary']['accountValue'])-sum(float(p['position']['unrealizedPnl']) for p in st['assetPositions'])
def bal(t): return B0-(cu[bisect.bisect_right(T,st['time'])]-cu[bisect.bisect_right(T,t)])
V={}
def vol(c,t,lag=0):
    if c not in V:
        fn=L+f'e1/hl1h/{c}.json'
        if not os.path.exists(fn):V[c]=None
        else:
            sp=E['volatility_ema_span_hours'];al=2/(sp+1);W=math.ceil(sp);K=json.load(open(fn));z=[math.log(float(k['h'])/float(k['l'])) for k in K];o=[]
            for i in range(len(K)):
                if i<W-1 or K[i]['T']<1798000000000: o.append((K[i]['T'],None));continue
                e=z[i-W+1]
                for q in z[i-W+2:i+1]: e=al*q+(1-al)*e
                o.append((K[i]['T'],e))
            V[c]=o
    if not V[c]:return None
    i=bisect.bisect_left(V[c],(t,0))-1-lag
    return V[c][i][1] if i>200 else None
def pstep(c,p): return 10.**-min(6-SZ[c],4-math.floor(math.log10(p)))
def dn(x,s):return round(math.floor(x/s+1e-9)*s,10)
def up(x,s):return round(math.ceil(x/s-1e-9)*s,10)
def nr(x,s):return round(math.floor(x/s+.5)*s,10)
def ladder(c,s,a,b,v,bid=9e18):
    out=[];qs=10.**-SZ[c]
    for _ in range(12):
        r=s*a/b/WEL
        if r>=1+E['trailing_grid_ratio'] or s==0:break
        cap=min(WEL*(1+E['trailing_grid_ratio'])*1.01,WEL)
        k=1+(s*a/b/cap)*E['grid_spacing_we_weight']+v*E['grid_spacing_volatility_weight']
        raw=min(a*(1-E['grid_spacing_pct']*k),bid)
        if raw<=0:break
        p=dn(raw,pstep(c,raw));q=nr(max(s*E['grid_double_down_factor'],b/p*cap*E['initial_qty_pct']),qs)
        w=(s*a+q*p)/b;w0=s*a/b;typ='0004'
        if w0>=cap*.999:break
        if w>cap*1.01:
            q=nr(q*(cap-w0)/(w-w0),qs);typ='0005'
        out.append((typ,p,q));a=(a*s+p*q)/(s+q);s=round(s+q,8);bid=min(bid,p)
    return out
def tp(c,s,a,b):
    r=s*a/b/WEL
    if r>=1+X['trailing_grid_ratio']:return None
    t0=pstep(c,a);p0=up(a*(1+X['grid_markup_start']),t0);p1=up(a*(1+X['grid_markup_end']),t0)
    p=up(p0+(p1-p0)*min(1,r),t0);full=b*WEL/a;qs=10.**-SZ[c]
    return p,min(round(s,8),up(full*X['grid_qty_pct'],qs))
H={}
for fn in (L+'e1/hist.json','/home/user/aa/research/data/0xc3b1bf1f1e6fb8161ef4dc2f34e2c56f70b94b11/orders.json'):
    for o in json.load(open(fn)):
        x=o['order'];H[x['oid']]=x
if __name__=='__main__':
    res=defaultdict(Counter);miss=defaultdict(list);pe=defaultdict(list);coins=defaultdict(Counter)
    for x in sorted(H.values(),key=lambda x:x['timestamp']):
        k=(x['cloid'] or '')[2:6];c=x['coin'];t=x['timestamp'];p=float(x['limitPx']);q=float(x['origSz'])
        if k not in('0004','0005','0007') :continue
        pt,s,a=pos(c,t);b=bal(t)
        if s==0: res[k]['flat']+=1;continue
        tk=pstep(c,p);lot=10.**-SZ[c]
        if k=='0007':
            g=tp(c,s,a,b);cand=[g] if g else []
        else:
            v=vol(c,t)
            if v is None: res[k]['no candles']+=1;continue
            cand=[(z[1],z[2]) for z in ladder(c,s,a,b,v)]
        res[k]['tested']+=1
        if not cand: res[k]['no order predicted']+=1;miss[k].append((time.strftime('%m-%d %H:%M:%S',time.gmtime(t/1e3)),c,p,q,s*a/b/WEL));continue
        g=min(cand,key=lambda z:abs(z[0]/p-1)+.1*abs(z[1]/q-1))
        dp=abs(g[0]-p)/tk;dq=abs(g[1]/q-1);pe[k].append(abs(g[0]/p-1))
        ex=dp<.01;ok1=dp<1.01;qo=abs(g[1]-q)<lot*1.01 or dq<1e-4;q1=dq<1e-3
        res[k]['price exact']+=ex;res[k]['price within 1 tick']+=ok1;res[k]['qty exact']+=qo;res[k]['qty within 0.1%']+=q1
        res[k]['both exact']+=ex and qo;ok=ok1 and q1;res[k]['price<=1tick and qty<=0.1%']+=ok
        res[k]['price<=0.1% and qty<=1%']+=(abs(g[0]/p-1)<1e-3 and dq<1e-2)
        coins[c][ok]+=1
        if not ok: miss[k].append((time.strftime('%m-%d %H:%M:%S',time.gmtime(t/1e3)),c,'real',p,q,'mine',g,'dticks %.1f dq %.4f sec since fill %.1f ratio %.3f'%(dp,dq,(t-pt)/1e3,s*a/b/WEL)))
    for k in res: 
        e=sorted(pe[k]);print(k,dict(res[k]),'median price err %.6f p90 %.6f'%(e[len(e)//2],e[int(len(e)*.9)]))
    print({c:(n[True],n[True]+n[False]) for c,n in coins.items()})
    for k in miss:
        print(k,'misses',len(miss[k]));[print('  ',*m) for m in miss[k][::max(1,len(miss[k])//12)]]
    print('orders',len(H),Counter((x['cloid'] or '')[2:6] for x in H.values()))
