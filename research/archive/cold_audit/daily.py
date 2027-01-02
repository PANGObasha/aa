import json,time,threading,os,urllib.request,urllib.error
from concurrent.futures import ThreadPoolExecutor
CUT=1793577600000;S=1625097600000
lock=threading.Lock();nxt=[0.]
def get(p,rate=7.5):
    for t in range(5):
        with lock:
            w=max(0,nxt[0]-time.time());nxt[0]=max(nxt[0],time.time())+1/rate
        time.sleep(w)
        r=urllib.request.Request('https://www.okx.com/api/v5/'+p,headers={'User-Agent':'research-client/1.0'})
        try:
            d=json.load(urllib.request.urlopen(r,timeout=20))
            if d['code']=='50011':time.sleep(2);continue
            return d
        except urllib.error.HTTPError as e:
            if e.code==403:print('403 STOP',flush=True);os._exit(3)
            time.sleep(1+2*t)
        except OSError:time.sleep(1+2*t)
    raise RuntimeError(p)
def span(inst,bar,a,b): # bars with a<=ms<b
    out=[];after=b
    while after>a:
        d=get(f'market/history-candles?instId={inst}&bar={bar}&limit=300&after={after}')['data']
        if not d:break
        out+=[[float(r[j]) for j in(0,1,2,3,4,7)] for r in d if int(r[0])>=a];after=int(d[-1][0])
    return out[::-1]
if __name__=='__main__':
    import sys
    sp=get('public/instruments?instType=SPOT')['data'];json.dump(sp,open('spot.json','w'))
    print([(x['instId'],time.strftime('%F',time.gmtime(int(x['listTime'])/1e3))) for x in sp if x['instId'].split('-')[0] in('LUNC','LUNA','FTT','USTC','FTM','MATIC','OM','CEL','SRM','WAVES') and x['quoteCcy'] in('USDT','USD')])
    I=[x for x in json.load(open('inst.json'))['data'] if x['settleCcy']=='USDT' and x['instCategory']=='1' and int(x['listTime'])<CUT-30*864e5]
    print('coins',len(I),flush=True)
    os.makedirs('d',exist_ok=True)
    def one(x):
        p='d/'+x['instId'].split('-')[0]+'.json'
        if not os.path.exists(p):json.dump(span(x['instId'],'1Dutc',max(S,int(x['listTime'])-864e5),CUT),open(p,'w'))
    list(ThreadPoolExecutor(6).map(one,I));print('done')
