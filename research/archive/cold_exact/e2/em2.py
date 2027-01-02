from em import *
def ev2(s0,s1,skip=2):
    out=[]
    for c,a,b,px,z in load():
        U=np.maximum(np.maximum(val(z,s0),val(z,s1)),val(z,(s0*s1)**.5))
        i=np.searchsorted(z[0],a,'right'); j=np.searchsorted(z[0],b,'right')-1
        cl=z[1][i:j-skip,4]/U[i-1:j-1-skip]-1
        # second-highest minute close: one-minute spikes can be missed by the loop
        out.append((c,px/U[j-1]-1,np.sort(cl)[-2] if len(cl)>2 else -9,z[1][j,4]/U[j-1]-1))
    return out
if __name__=='__main__':
    res=[]
    G=[5,15,30,60,100,150,200,250,300,330,360,390,420,450,480,520,560,620,700]
    for i,s0 in enumerate(G):
        for s1 in G[i:]:
            e=ev2(s0,s1); cut=min(x[1] for x in e); bf=max(x[2] for x in e); res.append((bf-cut,s0,s1,cut,bf))
    res.sort()
    for r in res[:25]: print('gap %.4f spans %d %d min cut %.4f max before %.4f'%r)
    for s in (res[0][1:3],(360,360),(385,620),(480,480)):
        print(s); [print('   ',x[0],'%.4f %.4f %.4f'%x[1:]) for x in ev2(*s)]
