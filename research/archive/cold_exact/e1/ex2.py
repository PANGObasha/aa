from ex import *
V=[(x,variants(x)) for x in C]
f=lambda bp,vs,x:any((lambda z:z[0]<=z[1]+2e-9)(iv(x,bp,v)) for v in vs)
for bp in np.arange(.087085,.087120,.000001):
    bad=[(ts(x['t']),x['c']) for x,vs in V if not f(bp,vs,x)]
    print(round(bp,7),len(V)-len(bad),bad[:5])
# a0 series at .0871
print('a0')
for x,vs in V:
    for v in vs:
        lo,hi,L=iv(x,.0871,v)
        if lo<=hi+2e-9: print(ts(x['t']),x['c'],len(x['os']),'%.7f %.7f'%(lo,hi),'%.2f'%L)
