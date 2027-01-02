from base import *
import bisect
H='/tmp/claude-0/s/215243093013/scratchpad/live/e1/'
ev=[]
for f in F+json.load(open(H+'newfills.json')): ev.append((f['time'],float(f['closedPnl'])-float(f['fee']),'fill'))
for x in json.load(open(H+'funding.json')): ev.append((x['time'],float(x['delta']['usdc']),'fund'))
for x in json.load(open(H+'ledger.json')):
    d=x['delta'];t=d['type']
    a={'vaultCreate':lambda:float(d['usdc']),'vaultDeposit':lambda:float(d['usdc']),'vaultWithdraw':lambda:-float(d['requestedUsd']),'vaultDistribution':lambda:-float(d['usdc'])}[t]()
    ev.append((x['time'],a,t))
ev.sort(key=lambda e:e[0]); TE=[e[0] for e in ev];CU=[];s=0
for e in ev: s+=e[1];CU.append(s)
def raw(t): return CU[bisect.bisect_right(TE,t)-1]+OFF
OFF=0
st=json.load(open(H+'state.json'));A0=float(st['marginSummary']['accountValue'])-sum(float(p['position']['unrealizedPnl']) for p in st['assetPositions'])
off0=A0-raw(st['time'])
s1=json.load(open(D+'state.json'));A1=float(s1['marginSummary']['accountValue'])-sum(float(p['position']['unrealizedPnl']) for p in s1['assetPositions'])
if __name__=='__main__': print('offsets',off0,A1-raw(s1['time']),A0)
OFF=off0
if __name__=='__main__':
    from vol5 import prep,iv;P=prep("dec")
    for x,vs in P:
        for v in vs[:1]: 
            _,_,L=iv(x,.0871,v); b=raw(x['t']); print(ts(x['t']),x['c'],'%.2f %.2f %.7f +-%.7f'%(L,b,L/b,x['dL']/b))
