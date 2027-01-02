import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from q import *
nx={}
for o in O:
    if o['ty']=='0007' and o['we']>.60 and not o['taker'] and o['q']<o['pos']*.999:
        c=o['coin'];d6=10.0**(6-META[c]['szDecimals']);A=int(o['avg']*d6+1e-6)/d6;d=10.0**-META[c]['szDecimals'];b=o['bal']
        print(T(o['t'])[:14],c,'we %.4f'%o['we'],'left %.4f'%(o['we']-o['q']*o['avg']/b),'pct (%.5f,%.5f]'%((o['q']-d)*A/b/1.248,o['q']*A/b/1.248),'with offset %.5f'%(o['q']*A/(b+offset(o['t']))/1.248))
print('largest single whole closes, ratio:',sorted([round(o['we']/1.248,4) for o in O if o['ty']=='0007' and abs(o['q']-o['pos'])<1e-6],reverse=True)[:12])
