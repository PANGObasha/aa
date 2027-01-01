from core import *
from multiprocessing import Pool
def j(s):return go(rnd('random, gate+volume',s))[0]
with Pool(4) as p:A=[x for T in p.map(j,range(200)) for x in T]
T,g,d=go(rule)
for n,X in(('rule',T),('random liquid',A)):
    f=np.array([x[3] for x in X if x[4]>1]);o=np.array([x[3] for x in X if x[4]<=1]);print(n,'full-ladder share of trips',round(len(f)/len(X),4),'mean net when full',f.mean().round(4),'worst',f.min().round(3),'| rest: mean bp',(1e4*o.mean()).round(2),'hold h',np.mean([x[1]-x[0] for x in X])/4)
m=np.mean([x[3] for x in A if x[4]>1]);print('rule growth if its full-ladder trips cost the random average:',np.prod([1+(m if x[4]>1 else x[3]) for x in T])-1)
r=[F['c'][k][N-1]/F['o'][k][S1]-1 for k in ok];print('list hold return mean/median',np.mean(r),np.median(r),'ZEC,LIT',[F['c'][cs.index(c)][N-1]/F['o'][cs.index(c)][S1]-1 for c in('ZEC','LIT')])
z=F['c'][cs.index('ZEC')][S1:];print('ZEC min order usd max',.01*z.max(), 'ctVal',[ (i['ctVal'],i['minSz']) for i in json.load(open('inst.json'))['data'] if i['instId']=='ZEC-USDT-SWAP'],'share of time >10$',np.mean(.01*z>10))
print('funding rule total %',100*sum(x[8] for x in T),'mean rate LIT/ZEC per event',[np.mean(list(FR[cs.index(c)].values())) for c in('LIT','ZEC')])
