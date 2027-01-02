from ladder import *
O=defaultdict(list)
for f in F:
    if (f.get('cloid')or'')[2:6]=='0007':O[f['oid']].append(f)
R=Counter();part=Counter();bad=[]
for o,fs in O.items():
    fs.sort(key=lambda f:f['time']);c=fs[0]['coin'];t=fs[0]['time'];m=time.strftime('%Y-%m',time.gmtime(t/1e3))
    i=bisect.bisect_left(P[c],(t,-1))-1;_,s,a=P[c][i];px=float(fs[0]['px'])
    g=tp(c,s,a,bal(t-1))
    R[m,'n']+=1
    if not g:R[m,'none']+=1;continue
    d=abs(g[0]-px)/pstep(c,px);R[m,'ok']+=d<=1.01
    if s*a/bal(t-1)/WEL>.5752:
        q=sum(float(f['sz']) for f in fs);part['n']+=1;part['qty ok']+=abs(q/g[1]-1)<.01;part['close whole']+=abs(q/s-1)<1e-6;print('>57.5%',m,c,round(s*a/bal(t-1)/WEL,4),'sold',q,'mine',g[1],'pos',s)
for m in sorted({k[0] for k in R}):print(m,'price within 1 tick',R[m,'ok'],'/',R[m,'n'],'no prediction',R[m,'none'])
print(part)
