# coins that outranked the chosen one: were they on his list?
import numpy as np,trips,fit2,collections,sys
def table(f,A0,R,al,sl=150,sv=520,margin=1.15,keep=20):
    G=np.load(f,allow_pickle=True).item();ent=sorted({r['coin'] for r in al if r['coin'] in G});allc=sorted(G)
    V,L,E=fit2.prep(G,A0,R,allc,sv,sl);V=np.nan_to_num(V);L=np.nan_to_num(L)
    ix=np.array([allc.index(c) for c in ent]);res=collections.defaultdict(list)
    for j,r in enumerate(R):
        k=allc.index(r['coin']);cut=-np.sort(-V[j,ix])[keep-1]
        for i in np.where((L[j]>margin*L[j,k])&(V[j]>=cut))[0]: res[allc[i]].append((r['t'],L[j,i]/L[j,k],E[j,i]<=.002))
    return res,ent
if __name__=='__main__':
    A0=1794360000000;al=trips.load();R=[r for r in al if r['t']>A0+1500*60000]
    res,ent=table('g15.npy',A0,R,al)
    F=collections.defaultdict(list)
    for r in al:F[r['coin']].append(r['t'])
    print(len(R),'trips; coin | times it beat the chosen coin by >15% | of those ready to buy | last/first | his entries in the window')
    F=dict(F)
    for c,v in sorted(res.items(),key=lambda kv:-len(kv[1])):
        print(c,'' if c in ent else 'NEVER',len(v),sum(x[2] for x in v),trips.T(v[0][0])[:5],trips.T(v[-1][0])[:5],'entries',sum(t>A0 for t in F.get(c,[])),'first ever',trips.T(F[c][0])[:5] if c in F else '-')
