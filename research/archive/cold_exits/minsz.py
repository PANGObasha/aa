from sim import *
I={i['instId']:i for i in json.load(open("/tmp/claude-0/s/215243093013/scratchpad/inst.json"))['data']}
E=entries();bad={};alln=set()
from collections import Counter
cnt=Counter(c for _,c,_,_ in E)
for c in cnt:
    b=c[1:] if c[0]=='k' and c[1:].isupper() else c
    i=I.get(f"{b}-USDT-SWAP")
    if not i: bad[c]='not on OKX';continue
    z=C(c)[:,3];x=z[~np.isnan(z)][-1]
    if c in('kBONK','kPEPE','kSHIB'): x/=1000
    lot=float(i['ctVal'])*float(i['ctMult'] or 1)*float(i['minSz']);v=lot*x
    if v>6: bad[c]=round(v,1)
print("OKX min order above $6:",bad); print("entries not on OKX",sum(cnt[c] for c in bad if bad[c]=='not on OKX'),"of",len(E))
# worst jittered events
import cmpr
W={}
for j in(1,3,6,12,24,48):
    for t,c,i,x in E:
        z=L(c)
        if i+j<len(z)-1 and z[i+j][3]==z[i+j][3]:
            r=sim(c,i+j,z[i+j][3]); 
            if r['worst']<-.15: W.setdefault((c,d(S0+r['i0']*BAR)[:5]),[]).append((round(float(r['worst']),2),round(float(r['ret']),2)))
for k,v in W.items(): print(k,len(v),min(v))
