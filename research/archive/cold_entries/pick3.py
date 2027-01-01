# coin rule on the full traded list; log range from OKX 15m (HL for coins OKX lacks), volume from HL 4h
import pickle,os
from gate2 import *
H=3600000;T0=1768435200000;N=(CUT-T0)//M;SP=1782864000000
def ew(x,mins,bar=15):
    a=1-(1-2/(mins+1))**bar;o=np.empty(len(x));e=x[0]
    for i,v in enumerate(x):e+=a*(v-e);o[i]=e
    return o
ever={o['coin'] for o in seq if o['ty'] in(0,1)}
cs=sorted(ever)
HL={d:{fn[:-5]:np.array([[x['t'],*[float(x[k]) for k in 'ohlcv']] for x in json.load(open(d+'/'+fn))]) for fn in os.listdir(d)} for d in('hl1h','hl4h')}
B=np.arange(N)*M+T0
def last(tt,v,bar): # value of the last bar completed by the start of 15m bar i+1 (end of bar i)
    o=np.full(N,np.nan);j=np.searchsorted(tt+bar,B+M,side='right')-1;ok=j>=0;o[ok]=v[j[ok]];o[ok&(B+M-tt[np.maximum(j,0)]-bar>2*bar)]=np.nan;return o
has={c:c in K for c in cs}
cl=np.full((len(cs),N),np.nan);op=cl.copy()
for k,c in enumerate(cs):
    if has[c]:cl[k]=last(K[c][:,0],K[c][:,4],M)
    else:
        a=HL['hl1h'].get(c);b=HL['hl4h'][c]
        cl[k]=last(b[:,0],b[:,4],4*H)
        if a is not None and len(a):z=last(a[:,0],a[:,4],H);cl[k]=np.where(np.isfinite(z),z,cl[k])
def LR(s):
    X=np.full((len(cs),N),np.nan)
    for k,c in enumerate(cs):
        if has[c]:a=K[c];X[k]=last(a[:,0],ew(np.log(a[:,2]/a[:,3]),s),M)
        else:
            b=HL['hl4h'][c];X[k]=last(b[:,0],ew(np.log(b[:,2]/b[:,3]),s,240),4*H)*.25  # sqrt-of-time scale
            a=HL['hl1h'].get(c)
            if a is not None and len(a):z=last(a[:,0],ew(np.log(a[:,2]/a[:,3]),s,60),H)*.5;X[k]=np.where(np.isfinite(z),z,X[k])
    return X
def VO(s):return np.array([last(HL['hl4h'][c][:,0],ew(HL['hl4h'][c][:,5]*HL['hl4h'][c][:,4],s,240),4*H) for c in cs])
def LOW(a=180,b=420):
    X=np.full((len(cs),N),np.nan)
    for k,c in enumerate(cs):
        if has[c]:x=K[c];X[k]=last(x[:,0],np.min([emas(x[:,4],z) for z in(a,b,(a*b)**.5)],0),M)
        else:
            x=HL['hl4h'][c];X[k]=last(x[:,0],ew(x[:,4],max(a,b),240),4*H)
            y=HL['hl1h'].get(c)
            if y is not None and len(y):z=last(y[:,0],np.min([ew(y[:,4],q,60) for q in(a,b,(a*b)**.5)],0),H);X[k]=np.where(np.isfinite(z),z,X[k])
    return X
# trip starts only (coin decided while flat)
I=[];held=set()
for o in seq:
    if o['ty'] in(0,1) and o['side']=='B' and o['psize']<1e-9 and o['t']>T0+18*864e5:I.append((o['t'],cs.index(o['coin']),o['lim']))
t=np.array([x[0] for x in I]);who=np.array([x[1] for x in I]);ix=((t-T0)//M-1).astype(int);n=np.arange(len(I));tr=t<SP
nz=lambda x:np.nan_to_num(x,nan=-1)
if __name__=='__main__':
    lrs={s:LR(s)[:,ix] for s in(30,60,90,120,180,240,360,480,720,1080)};vos={s:VO(s)[:,ix] for s in(240,720,1440,2880,5760,10080)}
    dist=cl[:,ix]/LOW()[:,ix]-1;dist[who,n]=np.minimum(dist[who,n],np.array([x[2] for x in I])/LOW()[:,ix][who,n]-1)
    pickle.dump((cs,t,who,lrs,vos,dist),open('p3.pkl','wb'));print('coins',len(cs),'starts',len(I),'fit',tr.sum())
    out=[]
    for vs,V in vos.items():
        vr=np.argsort(np.argsort(-nz(V),0),0)
        for keep in(5,6,7,8,9,10,12,14,16,18,20,24,30,40,60):
            for g in(.0195,.025,9):
                for s,X in lrs.items():
                    Y=nz(np.where((vr<keep)&(dist<=g),X,-1));top=Y.argmax(0);h=top==who;rk=(Y>Y[who,n]).sum(0);ok=Y[who,n]>0
                    out.append((h[tr].mean().round(3),h[~tr].mean().round(3),(ok&(rk<3))[tr].mean().round(2),(ok&(rk<3))[~tr].mean().round(2),vs,keep,g,s))
    print('tried',len(out),'top1 fit/confirm top3 fit/confirm volspan keep gate lrspan',*[tuple(float(y) for y in x) for x in sorted(out,reverse=True)[:12]],sep='\n')
    print('best confirm',max(out,key=lambda x:x[1]));
    for g in(.0195,.025,9):print(g,max(x for x in out if x[6]==g))
