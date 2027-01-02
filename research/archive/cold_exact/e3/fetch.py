import sys,json,os,time
sys.path.insert(0,'/home/user/aa/research')
import hl,trips
iv,lim=sys.argv[1],float(sys.argv[2]);t0=time.time()
if not os.path.exists('ctx.json'): json.dump(hl.info({'type':'metaAndAssetCtxs'}),open('ctx.json','w'))
m,c=json.load(open('ctx.json'))
v={a['name']:float(b['dayNtlVlm']) for a,b in zip(m['universe'],c) if not a.get('isDelisted')}
ent={r['coin'] for r in trips.load()}
L=sorted(v,key=lambda k:-v[k]);L=[x for x in L if x in ent]+[x for x in L[:int(sys.argv[3])] if x not in ent]
ms={'1m':60,'5m':300,'15m':900,'1h':3600,'4h':14400,'1d':86400}[iv]*1000
n=0
for x in L:
    p=f'hl/{x}_{iv}.json'
    if os.path.exists(p): n+=1;continue
    if time.time()-t0>lim: break
    now=int(time.time()*1000)
    d=hl.info({'type':'candleSnapshot','req':{'coin':x,'interval':iv,'startTime':now-5200*ms,'endTime':now}})
    json.dump(d,open(p,'w'));n+=1;time.sleep(2.5)
print(iv,n,'of',len(L))
