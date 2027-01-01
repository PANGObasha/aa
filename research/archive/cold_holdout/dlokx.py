# merged OKX candles: ok1/<c>.npy (1m, 2 Nov - 31 Dec) and ok15/<c>.npy (15m with warm-up). usage: dlokx.py coins... ; prefix 1m: forces 1m for a coin
import sys,json,os,time,urllib.request,urllib.error,numpy as np
R='/home/user/aa/research/data/';A=1793577600000;B=1798761600000;W=1790812800000 # 2 Nov, 1 Jan, 1 Oct
os.chdir('/tmp/claude-0/s/215243093013/scratchpad/h2')
def get(p):
    for k in range(6):
        time.sleep(.3)
        try:
            r=json.load(urllib.request.urlopen(urllib.request.Request('https://www.okx.com/api/v5'+p,headers={'User-Agent':'research-client/1.0'}),timeout=60))
            if r['code']=='0':return r['data']
            print(p,r['code'],r['msg'],flush=True)
            if r['code']=='51001':return []
        except urllib.error.HTTPError as e:
            if e.code==403:print('403 STOP',p,flush=True);os._exit(3)
            print(e.code,flush=True)
        except Exception as e:print(repr(e),flush=True)
        time.sleep(5*(k+1))
    sys.exit('gave up '+p)
inst=lambda c:(c[1:] if c[0]=='k' and c[1:].isupper() else c)+'-USDT-SWAP'
def fetch(c,bar,a,b): # a<=t<b
    out=[];af=b
    while af>a:
        r=get(f'/market/history-candles?instId={inst(c)}&bar={bar}&limit=300&after={af}')
        if not r:break
        out+=r;af=int(r[-1][0])
    return np.array([[float(x) for x in y[:6]] for y in reversed(out) if a<=int(y[0])<b]).reshape(-1,6)
def load(p):
    return np.array([[float(x) for x in y[:6]] for y in json.load(open(p))])
def agg(a):
    g=(a[:,0]//900000).astype(int);u,s=np.unique(g,return_index=True);e=np.r_[s[1:],len(a)]-1
    return np.c_[u*900000.,a[s,1],np.maximum.reduceat(a[:,2],s),np.minimum.reduceat(a[:,3],s),a[e,4],np.add.reduceat(a[:,5],s)]
def one(c,need1=False):
    f1=f'ok1/{c}.npy';f15=f'ok15/{c}.npy'
    if os.path.exists(f1) or (os.path.exists(f15) and not need1):return
    p=R+f'okx/{c}.json'
    if os.path.exists(p) or need1:
        a=load(p) if os.path.exists(p) else np.empty((0,6))
        a=a[(a[:,0]>=A)&(a[:,0]<B)]
        if len(a):a=np.r_[fetch(c,'1m',A,int(a[0,0])),a,fetch(c,'1m',int(a[-1,0])+60000,B)]
        else:a=fetch(c,'1m',A,B)
        np.save(f1,a);per=agg(a)
    else:per=fetch(c,'15m',A,B)
    w=R+f'okx_15m_wide/{c}.json'
    pre=load(w) if os.path.exists(w) else fetch(c,'15m',W,A)
    a=np.r_[pre[pre[:,0]<A],per];assert (np.diff(a[:,0])>0).all()
    np.save(f15,a);print(c,len(a),'holes',int((np.diff(a[:,0])>900000).sum()),'end',int((B-a[-1,0])/900000),flush=True)
def fund(c):
    p=f'fund/{c}.json'
    if os.path.exists(p):return
    out=[];af=B
    while af>A:
        r=get(f'/public/funding-rate-history?instId={inst(c)}&limit=400&after={af}')
        if not r:break
        out+=r;af=int(r[-1]['fundingTime'])
    json.dump(sorted([int(x['fundingTime']),float(x['realizedRate'] or x['fundingRate'])] for x in out if int(x['fundingTime'])>=A),open(p,'w'))
if __name__=='__main__':
    for c in sys.argv[1:]:
        if c[:3]=='1m:':one(c[3:],True)
        else:one(c);fund(c)
    print('DONE')
