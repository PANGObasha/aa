from state import *; from cnd import *; import bisect
O,h,_,_=build(); T=[x for x,_ in h];B=[y for _,y in h]
flows=sorted((x['time'],flow(x)) for x in led)
pos={};rows=[];i=0;miss=set()
N=(CUT-S0)//BAR; fi=0; nav=1.0;pk=1.0;peq=None;acc=0
ft=0
mult=lambda c:1
def low(c,b,k):
    z=C(c)
    if z is None or b>=len(z) or np.isnan(z[b,k]): miss.add(c);return None
    return float(z[b,k])
scale={}
for b in range(int((fills[0]['time']-S0)//BAR),int(N)):
    te=S0+(b+1)*BAR; fl=0
    while ft<len(flows) and flows[ft][0]<te: fl+=flows[ft][1];ft+=1
    st={c:tuple(v) for c,v in pos.items()}; lastpx={}
    while fi<len(fills) and fills[fi]['time']<te:
        f=fills[fi];fi+=1;c=f['coin'];s=float(f['sz']);x=float(f['px']);lastpx[c]=x
        q,a=pos.get(c,(0,0))
        if f['side']=='B': pos[c]=((q+s),(a*q+s*x)/(q+s))
        else:
            q-=s
            if q<1e-9: pos.pop(c,None)
            else: pos[c]=(q,a)
    k=bisect.bisect(T,te-1)-1
    bal=B[k] if k>=0 else 0
    def mark(p,col):
        u=0
        for c,(q,a) in p.items():
            x=low(c,b,col)
            if x is None: x=a
            else:
                if c not in scale: scale[c]=10**round(np.log10(a/x))
                x*=scale[c]
            u+=q*(x-a)
        return u
    eq=bal+mark(pos,3); lo=bal+mark(pos,2)
    if st and not pos: lo=min(lo,eq)
    if peq and peq+fl>0:
        base=peq+max(fl,0) ; r=(eq-peq-fl)/base; rl=(lo-peq-fl)/base
        nl=nav*(1+rl); nav*=1+r
    else: nl=nav
    pk=max(pk,nav); peq=eq
    g=sum(q*a for q,a in pos.values())
    rows.append((S0+b*BAR,nav,nl,nl/pk-1,lo-bal,bal,g/bal if bal else 0,max(pos,key=lambda c:pos[c][0]*pos[c][1]) if pos else '',(nl/nav-1)))
if __name__=="__main__":
    print("missing candles:",miss)
    print("NAV end",rows[-1][1],"maxDD on lows",min(r[3] for r in rows))
    used=[]
    for r in sorted(rows,key=lambda r:r[4]/max(r[5],1)):
        if all(abs(r[0]-u)>4*864e5 for u in used):
            used.append(r[0]);print(d(r[0]),r[7],f"open loss {r[4]:.0f} = {r[4]/r[5]:.1%} of bal {r[5]:.0f}, WE {r[6]:.2f}, DD {r[3]:.1%}")
            if len(used)>=14: break
    m={}
    for r in rows: m.setdefault(d(r[0])[:2],[]).append(r)
    pv=1
    for k,v in m.items(): print(k,f"ret {v[-1][1]/pv-1:+.1%} worst DD {min(x[3] for x in v):.1%} worst open {min(x[4]/max(x[5],1) for x in v):.1%}");pv=v[-1][1]
