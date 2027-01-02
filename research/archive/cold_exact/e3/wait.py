# replay every flat minute: which coin leads, and would it have been bought there (v7.9.1 score, n_positions 1)
import numpy as np,trips,sys,collections
import fit2
def setup(G,A0,R,al,coins,maxgap=10**9):
    """rows = flat minutes before each trip; returns trip id, minute, is_entry"""
    ends=np.array(sorted(q['end'] for q in al if q['end']));rows=[]
    for i,r in enumerate(R):
        p=ends[ends<=r['t']].max();a,b=p//60000,r['t']//60000
        for m in range(max(a,b-maxgap),b+1): rows.append((i,m,m==b))
    return rows
def run(s,LowE,rows,y,gate):
    """first minute where the leader is ready; returns per trip (coin ok, minutes early)"""
    top=s.argmax(1);ready=LowE[np.arange(len(top)),top]<=gate
    res={}
    for j,(i,m,e) in enumerate(rows):
        if i not in res and ready[j]: res[i]=(top[j]==y[i],m)
    lastm={i:m for i,m,e in rows}
    return [(res[i][0],lastm[i]-res[i][1]) if i in res else (False,-1) for i in sorted(lastm)], top
if __name__=='__main__':
    A0=1794360000000;G=np.load('g15.npy',allow_pickle=True).item()
    from fit1 import R,ent
    from r1m import D
    al=trips.load();y=[ent.index(r['coin']) for r in R];rows=setup(G,A0,R,al,ent)
    RR=[dict(t=m*60000) for _,m,_ in rows];print(len(rows),'flat minutes')
    last=np.array([e for _,_,e in rows])
    low=np.array([[np.nan if m-D[c][0]//60000>=len(D[c][3]) else D[c][3][m-D[c][0]//60000]/np.exp(0) for c in ent] for _,m,_ in rows])
    out=[]
    for sl in range(60,421,15):
        V,L,E=fit2.prep(G,A0,RR,ent,520,sl)
        for keep in(8,10,12,14,17,20,25,30,40,57):
            for we in(0,.1,.15,.2,.25,.3,.35,.4,.5):
                for wvol in(0,.1):
                    s=fit2.score(V,L,E,None,keep,(wvol,we,1-we-wvol),ret=True)
                    top=s.argmax(1);g=.002
                    rd=E[np.arange(len(top)),top]<=g
                    yy=np.array([y[i] for i,_,_ in rows])
                    hit=(top==yy)[last].sum()          # leader at the entry minute
                    false=(rd&~last).sum()                     # minutes the rule would already have bought
                    r,_=run(s,E,rows,y,g);ok=sum(a and d<=2 for a,d in r)
                    out.append((ok,hit,-false,sl,keep,we,wvol))
    out.sort(reverse=True)
    for o in out[:20]:print('first buy right coin within 2 min %d, leader at entry %d/15, early minutes %d | span %d keep %d we %.2f wvol %.1f'%(o[0],o[1],-o[2],*o[3:]))
    for we in(0,.1,.15,.2,.25,.3,.35,.4,.5):print(we,max(o for o in out if o[5]==we))
