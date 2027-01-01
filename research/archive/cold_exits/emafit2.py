from sim import *; import itertools
O,h,_,_=build()
# full intervals: from the fill that took WE over 1.13 until WE fell below 1.0; end reason
iv=[];cur={}
for o in O:
    c=o['coin'];we2=(o['pos']*o['avg']+(o['n'] if o['side']=='B' else -o['q']*o['avg']))/o['bal']
    if we2>=1.13 and c not in cur: cur[c]=(o['t'],o['avg'])
    elif c in cur and we2<1.0: iv.append((c,cur[c][0],o['t'],o['ty'],o['px']));cur.pop(c)
print([(c,d(a),d(b),t) for c,a,b,t,_ in iv])
print("trailing exits")
for o in O:
    if o['ty']==8 and o['n']/o['bal']>.2:
        c=o['coin'];j=int((o['t']-S0)//BAR);a=[x for x in iv if x[0]==c and x[1]<o['t']<=x[2]+1][0];i=int((a[1]-S0)//BAR);s=10**round(np.log10(o['px']/C(c)[j,3]))
        print(c,d(o['t']),f"sold {o['px']/o['avg']-1:+.2%}; highs since full:",[(f"{H*s/o['avg']-1:+.2%}",f"{cl*s/o['avg']-1:+.2%}") for H,cl in C(c)[i:j+2][:,[1,3]]][-10:])
V=[x for x in iv if x[3]==9]; N_=[x for x in iv if x[3]!=9]
G=[30,60,120,180,240,360,480,600,720,900,1080,1440,1800,2400,2900]
res=[]
for a,b in itertools.combinations_with_replacement(G,2):
    m=round((a*b)**.5);rows=[]
    for c,t0,t1,ty_,px in iv:
        i=int((t0-S0)//BAR);j=int((t1-S0)//BAR);z=C(c);U=np.max([EMA(c,s) for s in (a,b,m)],0)
        before=np.nanmax(z[i+1:j,1]/U[i:j-1]) if j>i+1 else 0
        s=10**round(np.log10(px/z[j,3]));at=px/s/U[j-1]; rows.append((c,ty_,before-1,at-1))
    lo=max([r[2] for r in rows]);hi=min([r[3] for r in rows if r[1]==9]) # need lo< d <=hi
    res.append((lo-hi,a,b,lo,hi,rows))
res.sort(key=lambda r:r[0])
for r in res[:8]: print(f"gap {r[0]:+.4f} spans {r[1]} {r[2]} max-before {r[3]:+.4f} min-at {r[4]:+.4f}")
for r in res[0][5]: print(r[0],r[1],f"before {r[2]:+.4f} at {r[3]:+.4f}")
