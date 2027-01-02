"""OKX 1m candles for a window: dlok.py COIN start end (UTC MM-DD)"""
import sys,json,time,os,urllib.request,datetime as dt
c,a,b=sys.argv[1:4]; ms=lambda s:int(dt.datetime.strptime('2026-'+s,'%Y-%m-%d').replace(tzinfo=dt.timezone.utc).timestamp()*1000)
s,e=ms(a),ms(b);out=[];after=e;t0=time.time()
while after>s and time.time()-t0<100:
    u=f"https://www.okx.com/api/v5/market/history-candles?instId={c}-USDT-SWAP&bar=1m&limit=300&after={after}"
    r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-client/1.0'}),timeout=30))
    d=r['data']
    if not d: break
    out+=d;after=int(d[-1][0]);time.sleep(.35)
out=[x for x in reversed(out) if int(x[0])>=s]
json.dump(out,open(f'ok/{c}_{a}.json','w'));print(c,a,len(out),(e-s)//60000)
