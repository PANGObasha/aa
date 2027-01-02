import json,time,urllib.request
def get(p):
    r=urllib.request.Request('https://www.okx.com/api/v5/'+p,headers={'User-Agent':'research-client/1.0'})
    return json.load(urllib.request.urlopen(r,timeout=20))
CUT=1793577600000
live={x['instId'] for x in json.load(open('inst.json'))['data']}
c='LUNA LUNC FTT SRM ANC MIR UST USTC WAVES CELR CEL OMG XEM BTM REEF TORN MATIC FTM EOS MKR SNT KLAY STORJ BAND RAY REN BNT SOS LUNA2 TITAN DORA PERP ANT OM MOVE ACT FLM ZEN BADGER KSM NEO SUSHI'.split()
for x in c:
    i=x+'-USDT-SWAP'
    if i in live:print(x,'live now',end='; ');continue
    try:
        r=get(f'market/history-candles?instId={i}&bar=1Dutc&limit=300&after={CUT}');d=r['data']
        print(x,r['code'],r['msg'],len(d),d and time.strftime('%F',time.gmtime(int(d[-1][0])/1e3)))
    except urllib.error.HTTPError as e:
        print(x,e.code,e.read()[:150])
        if e.code==403:break
    time.sleep(.3)
