# worst trips, and what the missing coins do in Feb-Nov 2026
import years,collections;from years import *
m=setup();years.m=m;s,e=spans()['Feb-Nov1 26'];ts=lambda j:str(np.datetime64(m['t0']+int(j)*BAR,'ms'))[:16]
import os,json
V={f[:-5] for f in os.listdir('/home/user/aa/research/data/okx_15m_wide')}
L={x['instId'].split('-')[0]:int(x['listTime']) for x in json.load(open('inst.json'))['data'] if x['settleCcy']=='USDT'}
for n in('vault sizes, as claimed','cap126 cut 0bp'):
    T,g,d=simulate(m,VAR[n],s,e);print(n,g)
    inn=[t for t in T if m['coins'][t[2]] in V];print(' trips in coins of the engineer files',len(inn),'sum',sum(t[3] for t in inn),'others',len(T)-len(inn),sum(t[3] for t in T)-sum(t[3] for t in inn))
    for t in sorted(T,key=lambda t:t[3])[:8]:print('  ',m['coins'][t[2]],ts(t[0]),ts(t[1]),[round(float(x),3) for x in t[3:6]],t[6:],'listed days',round((m['t0']+t[0]*BAR-L[m['coins'][t[2]]])/864e5), 'in their files',m['coins'][t[2]] in V)
T=simulate(m,VAR['vault sizes, as claimed'],s,e)[0];t=T[-1];k=t[2]
for j in range(t[0],min(t[1]+3,t[0]+40)):print(ts(j),*[m[x][k,j] for x in 'ohlc'])
# only vault-file coins, same pipeline; then an age limit (chosen AFTER seeing the results)
def only(ok):
    b=load();L2=m['liquid']&ok
    q=dict(m);sp=SPREAD;q['liquid']=L2;q['best']=np.where(L2,sp,-1).argmax(0);return q
b=load();x=np.full((3,)+m['c'].shape,np.nan)
for k,c in enumerate(m['coins']):x[:,k,((b[c][:,0]-m['t0'])//BAR).astype(int)]=b[c][:,[2,3,5]].T
SPREAD=np.nan_to_num(ema(np.log(x[0]/x[1]),per_bar(180)));tt=m['t0']+np.arange(m['c'].shape[1])*BAR
age=(tt[None]-np.array([L[c] for c in m['coins']])[:,None])/864e5
for days in(20,90,180,365,730):
    q=only(age>=days)
    for n in('vault sizes, as claimed','cap126 cut 0bp','cap295 cut 0bp'):print('listed >=',days,n,*[f"{y}: {r[1]:+.0%}/{r[2]:.0%}" for y,(s_,e_) in spans().items() for r in[simulate(q,VAR[n],s_,e_)]],flush=True)
q=only(np.array([[c in V] for c in m['coins']]))
print('vault-file coins inside my top 15',[f"{r[1]:+.0%}/{r[2]:.0%}" for n in('vault sizes, as claimed','cap126 cut 0bp','cap295 cut 0bp') for r in[simulate(q,VAR[n],s,e)]])
