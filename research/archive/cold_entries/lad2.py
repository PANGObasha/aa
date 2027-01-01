from mech import *
# first-hour full ladders: initial fill -> recursive positions. Use ladders right after an initial fill (position = initial)
F={}
for d in L:
    if typ(d)==0 and 'filled' in d['ev']:F.setdefault(d['coin'],[]).append((d['ev']['filled'],float(d['limitPx']),float(d['origSz'])))
X=[]
for c,fs in F.items():
    fs.sort()
    for i,(t,p,q) in enumerate(fs):
        end=fs[i+1][0] if i+1<len(fs) else 9e18
        # fills of partials/reentries: stop the window at the first re-entry fill
        ends=[d['ev']['filled'] for d in L if d['coin']==c and 'filled' in d['ev'] and d['ev']['filled']>t]
        end=min([end]+ends)
        # a "batch": orders alive at the same time
        g=[d for d in L if d['coin']==c and typ(d) in(4,5,6) and t<=d['timestamp']<end]
        if not g:continue
        # all 5-min clusters
        cl=[[g[0]]]
        for d in g[1:]:
            if d['timestamp']-cl[-1][-1]['timestamp']<400000:cl[-1].append(d)
            else:cl.append([d])
        for b in cl:
            s={}
            for d in b:s[float(d['limitPx'])]=d
            b=sorted(s.values(),key=lambda d:-float(d['limitPx']))
            n=q;a=p;ok=True;ds=[];cost=[]
            for d in b:
                px,sz=float(d['limitPx']),float(d['origSz'])
                if typ(d)==4 and abs(sz/n-1.33)>.01:ok=False;break
                ds.append(1-px/a);cost.append(n*a);a=(a*n+px*sz)/(n+sz);n+=sz
            if ok and len(b)>=5 and typ(b[-1]) in (5,6):X.append((U(b[0]['timestamp']),c,len(b),typ(b[-1]),round(q*p),round(n*a),ds,cost))
for x in X[:60]:
    r=np.array(x[7])/x[5]; d=np.array(x[6]); sl=(d-d[0])[1:]/(r-r[0])[1:]
    print(*x[:6],'d%',(100*d).round(3),'r',r.round(4),'slope',sl.round(4),'d at r=0',round(100*(d[0]-sl[-1]*r[0]),3))
