from ladder import *
n=ok=0;bad=[]
for x in H.values():
    if (x['cloid']or'')[2:6]!='0000':continue
    c=x['coin'];t=x['timestamp'];p=float(x['limitPx']);q=float(x['origSz']);_,s,a=pos(c,t)
    m=nr(bal(t)*WEL*E['initial_qty_pct']/p,10.**-SZ[c]);n+=1;g=abs(m-q)<=1.01*10.**-SZ[c] or abs(m/q-1)<1e-4;ok+=g
    if not g:bad.append((time.strftime('%m-%d %H:%M:%S',time.gmtime(t/1e3)),c,q,m,s))
print('initial qty',ok,n,bad[:8])
O=defaultdict(list)
for f in F:O[f['oid']].append(f)
U=C['loss_cut'];
for typ,pc,name in(('0009',U['close_pct'],'unstuck'),('0008',X['trailing_qty_pct'],'trailing close')):
    R=[]
    for o,fs in O.items():
        if (fs[0].get('cloid')or'')[2:6]!=typ:continue
        fs.sort(key=lambda f:f['time']);c=fs[0]['coin'];t=fs[0]['time'];q=sum(float(f['sz']) for f in fs)
        i=bisect.bisect_left(P[c],(t,-1))-1;_,s,a=P[c][i];b=bal(t-1)
        pnl=sum(float(f['closedPnl'])-float(f['fee']) for f in fs)
        R.append((t,c,s*a/b/WEL,q*a/b/WEL,pnl,pnl/b,float(fs[0]['px'])/a-1,s*a/b))
    R.sort();print(name,'n',len(R),'sum pnl',round(sum(r[4] for r in R)),'config',pc)
    for r in R[-25:]:print('  ',time.strftime('%m-%d %H:%M',time.gmtime(r[0]/1e3)),r[1],'pos/limit %.3f sold/limit %.4f pnl %.0f (%.2f%% of balance) px vs avg %.4f exposure %.3f'%(*r[2:5],r[5]*100,*r[6:]))
