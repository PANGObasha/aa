# dollar ladder at $500, config.toml values only
import tomllib
C=tomllib.load(open('/home/user/aa/live/config.toml','rb'));E=C['entry'];U=C['loss_cut']
def run(B,first,v=.01):
    W=first/(B*E['initial_qty_pct']);lim=W*B;a=1.;s=first;rows=[(first,0.)]
    cap=W*(1+E['trailing_grid_ratio'])*1.01
    while True:
        r=s*a/B/W
        if r>=1+E['trailing_grid_ratio']:break
        p=a*(1-E['grid_spacing_pct']*(1+s*a/B/cap*E['grid_spacing_we_weight']+v*E['grid_spacing_volatility_weight']))
        q=max(s*E['grid_double_down_factor'],first/p)
        w=(s*a+q*p)/B
        if w>cap*1.01:q*=(cap-s*a/B)/(w-s*a/B)
        a=(a*s+p*q)/(s+q);s+=q;rows.append((q*p,1-p))
    return W,lim,rows,a,s,p
for B in(500,):
  for f in(6,10,17,20):
    for v in(.008,.015,.03):
        W,lim,r,a,s,p=run(B,f,v);c=s*a;loss=s*(a-p)
        # further drop from last ladder price to where equity = ~1% maintenance, all rungs filled to the full limit
        liq=(c-B)/(s*.99)
        print(f'first {f} vol1h {v}: limit {W:.3f}x = ${lim:.0f} ({"refused" if W>3.6 else "ok"}), orders '+' '.join(f'${x:.0f}@-{d*100:.1f}%' for x,d in r)+f'; ladder cost ${c:.0f}, last order at -{(1-p)*100:.1f}%, paper loss there ${loss:.0f} ({loss/B*100:.0f}%), avg -{(1-a)*100:.1f}%, liquidation approx {"none" if liq<=0 else f"-{(1-liq)*100:.0f}% from first"}; cut budget ${U["loss_allowance_pct"]*W*B:.0f}; margin at 4x ${c/4:.0f}')
# restart re-anchor cases
q=E['initial_qty_pct']
for f,B0,B1 in((6,500,430),(6,500,575),(10,500,400),(17,500,485),(6,500,170)):
    w0=f/(B0*q);w1=f/(B1*q);print(f'first {f}: start {B0} limit {w0:.3f}x, balance {B1}: keeps running ${w0*B1:.0f}, after restart {w1:.3f}x ${w1*B1:.0f}',"REFUSED" if w1>3.6 else '')
for f in(6,10,17,20):print(f,'refused below balance',round(f/(3.6*q),1))
