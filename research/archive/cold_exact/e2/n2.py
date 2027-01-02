import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from c7 import *
import numpy as np
AF=np.array(AF);d=run(.01346,.00463,A=AF);d2=run(.01346,.00463,L=.624,A=AF)
print('exact L',(d==0).sum(),'exact with L/2 only',((d!=0)&(d2==0)).sum(),'of',len(d))
# time two coins were held
iv=[];n=collections.defaultdict(float)
hold=[]
for o in O:
    b=sum(v>1e-9 for v in n.values()); n[o['coin']]=o['pos']+(o['q'] if o['side']=='B' else -o['q'])
    if n[o['coin']]<1e-6*max(o['pos'],1e-9) : n[o['coin']]=0
    hold.append((o['t'],sum(v>1e-9 for v in n.values())))
ht=[h[0] for h in hold]
byoid={o['oid']:o for o in O}
for i in np.where(d!=0)[0]:
    o=byoid[X[i][9]]
    prev=[x for x in O if x['coin']==o['coin'] and x['t']<o['t']][-1]['t']
    a=bisect.bisect_left(ht,prev-1);b=bisect.bisect_right(ht,o['t'])
    print(T(o['t'])[:14],o['coin'],'we %.4f'%w[i],'d',d[i],'d(L/2)',d2[i],'max coins held',max(h[1] for h in hold[a:b]))
# share exact when two held throughout
