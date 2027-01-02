from ladder import *
# concurrent positions over time
e=[]
for c,a in P.items():
    prev=0
    for t,s,_ in a:
        now=s>0
        if now!=prev: e.append((t,c,now));prev=now
e.sort();op={};seg=[];last=None
for t,c,n in e:
    if last is not None: seg.append((last,t,tuple(sorted(op))))
    if n:op[c]=t
    else:op.pop(c,None)
    last=t
g=defaultdict(float)
for a,b,o in seg:g[(time.strftime('%Y-%m',time.gmtime(a/1e3)),len(o))]+=(b-a)/36e5
for m in sorted({k[0] for k in g}):print(m,{k[1]:round(v,1) for k,v in sorted(g.items()) if k[0]==m})
print('since 26 Nov, >1 coin and >5min:')
for a,b,o in seg:
    if a>1795651200000 and len(o)>1 and b-a>300000: print(time.strftime('%m-%d %H:%M',time.gmtime(a/1e3)),round((b-a)/36e5,2),'h',o)
