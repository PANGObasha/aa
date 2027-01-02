import numpy as np,trips,sys,fit2,collections
from wait import setup,run
A0=1794360000000;G=np.load('g15.npy',allow_pickle=True).item()
al=trips.load();ent=sorted({r['coin'] for r in al if r['coin'] in G})
R=[r for r in al if r['t']>A0+1500*60000];y=[ent.index(r['coin']) for r in R]
rows=setup(G,A0,R,al,ent,240);RR=[dict(t=m*60000) for _,m,_ in rows]
last=np.array([e for *_,e in rows]);ti=np.array([i for i,*_ in rows]);yy=np.array([y[i] for i in ti])
if __name__=='__main__':
    print(len(R),'trips',len(rows),'flat minutes')
    sv=520;out=[]
    for sl in map(int,sys.argv[1].split(',')):
        V,L,E=fit2.prep(G,A0,RR,ent,sv,sl)
        for keep in(12,16,20,24,28,34,57):
            for we in(0,.05,.1,.15,.2,.25,.3,.4):
                for wv in(0,.05,.1,.2):
                    s=fit2.score(V,L,E,None,keep,(wv,we,1-we-wv),ret=True);top=s.argmax(1)
                    rd=E[np.arange(len(top)),top]<=.002;hit=(top==yy)[last].mean()
                    r,_=run(s,E,rows,y,.002);co=np.mean([a for a,d in r]);ok=np.mean([a and d<=5 for a,d in r])
                    out.append((round(ok,3),round(co,3),round(hit,3),round(float((rd&~last).sum()/(~last).sum()),3),sl,keep,we,wv))
    out.sort(reverse=True)
    print('right coin within 5 min | right coin first | leader at entry | share of idle minutes rule would buy | span keep w_ready w_vol')
    for o in out[:10]:print(*o)
    for k,n in((4,'span'),(5,'keep'),(6,'w_ready'),(7,'w_vol')):
        for v in sorted({o[k] for o in out}):
            b=[o for o in out if o[k]==v];print(n,v,'best',max(b)[:3],'best leader',max(b,key=lambda o:o[2])[2:])
