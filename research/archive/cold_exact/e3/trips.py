import json,sys,collections,datetime as D
sys.path.insert(0,'/home/user/aa/research')
import backtest as B
L='/tmp/claude-0/s/215243093013/scratchpad/live/'
T=lambda t:D.datetime.fromtimestamp(t/1e3,D.UTC).strftime('%m-%d %H:%M:%S')
def load():
    F=B.in_order(json.load(open(L+'fills_all.json')))
    F=[f for f in F if f['dir'] in('Open Long','Close Long','Settlement')]
    pos={};cur={};out=[]
    for f in F:
        c=f['coin'];s=float(f['startPosition']);z=float(f['sz'])*(1 if f['side']=='B' else -1)
        if s==0 and z>0: cur[c]=dict(coin=c,t=f['time'],px=float(f['px']),ty=(f.get('cloid') or '')[2:6],taker=f['crossed'],net=0.,n=0,maxntl=0.,oid=f['oid'],end=None,et='');out.append(cur[c])
        if c not in cur: continue
        q=cur[c];q['net']+=float(f['closedPnl'])-float(f['fee']);q['n']+=1;q['maxntl']=max(q['maxntl'],(s+z)*float(f['px']))
        if abs(s+z)<1e-9*max(1,s): q['end']=f['time'];q['et']=(f.get('cloid') or '')[2:6];del cur[c]
    return out
if __name__=='__main__':
    R=load();print(len(R),collections.Counter(r['ty'] for r in R))
    m=collections.defaultdict(collections.Counter)
    for r in R:m[T(r['t'])[:2]][r['coin']]+=1
    import itertools
    ov=0;last=0
    for r in sorted(R,key=lambda r:r['t']):
        if r['t']<last: ov+=1
        last=max(last,r['end'] or 9e15)
    print('overlapping starts',ov)
    for k in sorted(m,key=lambda k:(k=='01',k)):print(k,sum(m[k].values()),dict(m[k].most_common()))
    fl=collections.defaultdict(list)
    for r in R:fl[r['coin']].append(r)
    for c,v in sorted(fl.items(),key=lambda kv:kv[1][0]['t']):print(c,len(v),T(v[0]['t']),T(v[-1]['t']),round(sum(x['net']for x in v)))
