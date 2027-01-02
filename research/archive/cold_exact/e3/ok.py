import json,os,glob,numpy as np,trips
O='/home/user/aa/research/data/okx/';T0=1793491200000  # 1 Nov 2026 00:00
import datetime as D_
def okname(c): return {'kPEPE':'PEPE','kBONK':'BONK','kSHIB':'SHIB','kFLOKI':'FLOKI'}.get(c,c)
def load(c):
    p=O+okname(c)+'.json';q=f'okc_{c}.npy'
    if os.path.exists(q): return np.load(q)
    h='../../h2/ok1/'+okname(c)+'.npy'
    if os.path.exists(h): a=np.load(h)
    elif os.path.exists(p): a=np.array([[float(x) for x in r[:5]] for r in json.load(open(p))])
    else: return None
    np.save(q,a);return a
if __name__=='__main__':
    a=load('LIT');print(a.shape,a[0],a[-1],trips.T(a[0,0]),trips.T(a[-1,0]))
    b=np.load('../../h2/ok1/AERO.npy');print(b.shape,b.dtype,b[0],b[-1],trips.T(b[0][0]),trips.T(b[-1][0]))
    ent=sorted({r['coin'] for r in trips.load()})
    print('no OKX 1m:',[c for c in ent if load(c) is None])
