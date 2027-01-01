# refine gate; fit on Feb-Jun, confirm Jul-Nov 1; then coin pick among coins that pass the gate
from pick import *
CL=grid(lambda a:a[:,4])
mins=(t%M)/6e4;px=np.array([x[2] for x in I]);tk=np.array([o['taker']>0 for o in seq if o['ty']==0 and o['coin'] in K and o['t']>T0+12*864e5])
raw={}
def em(s):
    if s not in raw:raw[s]=grid(lambda a:emas(a[:,4],s))
    return raw[s]
def at(s):
    k=(1-2/(s+1))**mins;return em(s)[who,ix]*k+(1-k)*(CL[who,ix]+px)/2
if __name__=='__main__':
    S=[120,150,180,210,240,270,300,330,360,390,420,440,460,480,520,600];out=[]
    for a in S:
        for b in S:
            if b<a:continue
            d=(px/np.minimum(np.minimum(at(a),at(b)),at(round((a*b)**.5)))-1)*1e4
            w=np.array([((d[~tk&tr]>=g)&(d[~tk&tr]<g+8)).mean() for g in range(100,260,2)]);j=w.argmax();g=100+2*j
            out.append((w[j].round(3),g,a,b,((d[~tk&~tr]>=g)&(d[~tk&~tr]<g+8)).mean().round(3),np.percentile(d[tr],[50,90,95,98]).round(),np.percentile(d[~tr],[50,90,95,98]).round()))
    print('tried',len(out),*sorted(out,key=lambda x:-x[0])[:10],sep='\n')
    _,g,a,b=max(out,key=lambda x:x[0])[:4];d=(px/np.minimum(np.minimum(at(a),at(b)),at(round((a*b)**.5)))-1)*1e4
    for m in range(2,12):
        q=np.array([int(U(x)[:2])==m for x in t]);z=d[q&~tk];hh=np.histogram(z,np.arange(100,260,8))
        print(m,q.sum(),'mode bin',hh[1][hh[0].argmax()],hh[0].max()/len(z),'p95',np.percentile(d[q],[50,95]).round())
