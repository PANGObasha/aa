import need,os,calendar,random
from need import *
from daily import get,span
from concurrent.futures import ThreadPoolExecutor
hit=np.array([[((rank[k]<15)&(V[k]>0)&(mon==m)).any() for m in ms] for k in range(len(cs))])
hit[:,[m<'2021-12' for m in ms]]=False
H=hit.copy();H[:,1:]|=hit[:,:-1];H[:,:-1]|=hit[:,1:]
jobs=[]
for q,m in enumerate(ms):
    y,mo=map(int,m.split('-'));a=calendar.timegm((y,mo,1,0,0,0))*1000;b=min(calendar.timegm((y+mo//12,mo%12+1,1,0,0,0))*1000,CUT)
    for k in np.flatnonzero(H[:,q]):
        if (V[k][mon==m]>0).any():jobs.append((m,cs[k],a,b))
def one(j):
    m,c,a,b=j;p=f'p/{c}.{m}.npy'
    if os.path.exists(p):return
    try:np.save(p,np.array(span(c+'-USDT-SWAP','15m',a,b)))
    except Exception as e:print('ERR',c,m,e,flush=True)
if __name__=='__main__':
    print(len(jobs),flush=True)
    with ThreadPoolExecutor(14) as ex:
        for n,_ in enumerate(ex.map(one,jobs)):
            if n%100==0:print(n,jobs[n][0],time.strftime('%T'),flush=True)
    print('done')
