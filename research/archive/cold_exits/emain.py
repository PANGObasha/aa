from sim import *; import itertools
O,_,_,_=build()
E=[o for o in O if o['ty']==0 and o['pos']==0 and C(o['coin']) is not None and o['coin'] not in('IP','XMR','TON','CAKE','kBONK','kPEPE','kSHIB')]
U=[o for o in O if o['ty']==9 and o['coin']!='IP']
G=[60,120,240,360,480,600,720,900,1080,1440,2000,2900]
def rat(o,sp,f):
    z=C(o['coin']);j=int((o['t']-S0)//BAR);
    if not z[j,3]==z[j,3]: return np.nan
    s=10**round(np.log10(o['px']/z[j,3])); return o['px']/s/f([EMA(o['coin'],x)[j-1] for x in sp])-1
res=[]
for a,b in itertools.combinations_with_replacement(G,2):
    sp=(a,b,round((a*b)**.5)); r=np.array([rat(o,sp,min) for o in E]);r=r[r==r];u=np.array([rat(o,sp,max) for o in U])
    res.append((np.percentile(r,75)-np.percentile(r,25),a,b,np.percentile(r,[5,25,50,75,95]).round(4),u.round(4)))
res.sort(key=lambda r:r[0])
for r in res[:8]: print(*r)
print(len(E))
