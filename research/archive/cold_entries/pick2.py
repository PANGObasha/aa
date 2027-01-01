from gate3 import *
low=np.minimum(np.minimum(em(180),em(420)),em(275))
V=grid(lambda a:ew(a[:,7],1440))[:,ix];V=np.nan_to_num(V,nan=-1);vr=np.argsort(np.argsort(-V,0),0)
dist=CL[:,ix]/low[:,ix]-1
out=[]
for g in (.01,.015,.0175,.0195,.0215,.025,.03,9):
    for s in (120,240,360):
        X=grid(lambda a:ew(np.log(a[:,2]/a[:,3]),s))[:,ix]
        for keep in (12,20,25,35,60):
            ok=(vr<keep)&(dist<=g);Y=np.nan_to_num(np.where(ok,X,-1),nan=-1);top=Y.argmax(0);h=top==who
            out.append((h[tr].mean().round(3),h[~tr].mean().round(3),g,s,keep))
print('gate-pass pick, tried',len(out),*sorted(out,reverse=True)[:8],sep='\n')
print('no gate',max(o for o in out if o[2]==9))
# when top coin mismatches: was the top coin above the gate?
X=grid(lambda a:ew(np.log(a[:,2]/a[:,3]),240))[:,ix];Y=np.nan_to_num(np.where(vr<25,X,-1),nan=-1);top=Y.argmax(0);bad=top!=who
print('mismatch',bad.sum(),'top coin above gate',(dist[top,n][bad]>.0195).mean().round(2),'when match',(dist[top,n][~bad]>.0195).mean().round(2))
from collections import Counter
print('skipped top coins',Counter((cs[k],bool(x)) for k,x in zip(top[bad],dist[top,n][bad]>.0195)).most_common(20))
print('months of first use per coin',{c:U(min(x for x,w in zip(t,who) if cs[w]==c))[:5] for c in cs if (who==cs.index(c)).any()})
