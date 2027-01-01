# coins on HL and OKX that reached the top 18 by HL day-EMA volume in the period
import json,os,numpy as np
H4=14400000;A=1793577600000;B=1798761600000
s={i['instId'] for i in json.load(open('inst.json'))['data'] if i['state']=='live'};cs=[];V=[]
def ew(x):
    a=1-(1-2/1441)**240;e=x[0];o=[]
    for v in x:e+=a*(v-e);o.append(e)
    return o
for c in json.load(open('uni.json')):
    n=(c[1:] if c[0]=='k' and c[1:].isupper() else c)+'-USDT-SWAP'
    if n not in s or not os.path.exists(f'hl4h/{c}.json'):continue
    r=json.load(open(f'hl4h/{c}.json'))
    if not r:continue
    o=np.zeros((B-A)//H4);e=ew([float(x['v'])*float(x['c']) for x in r])
    for x,v in zip(r,e):
        j=(x['t']-A)//H4
        if 0<=j<len(o):o[j]=v
    cs.append(c);V.append(o)
V=np.array(V);R=np.argsort(np.argsort(-V,0),0);w=[c for c,r in zip(cs,R) if r.min()<18]
print(len(cs),len(w),w);open('wide.txt','w').write(' '.join(w))
