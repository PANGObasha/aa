from state import *; from cnd import *; 
O,h,_,_=build()
r=[o for o in O if o['ty']==4 and o['pos']>0 and C(o['coin']) is not None]
W=7.63
def lr_ema(c,span,step=4):
    z=C(c);m=len(z)//step; hi=np.nanmax(z[:m*step,1].reshape(m,step),1);lo=np.nanmin(z[:m*step,2].reshape(m,step),1)
    x=np.nan_to_num(np.log(hi/lo));a=2/(span+1);e=np.zeros(m);e[0]=x[0]
    for i in range(1,m): e[i]=e[i-1]+a*(x[i]-e[i-1])
    return e
print(len(r),len({o['coin'] for o in r}))
cutT=1782864000000
y=np.array([100*(1-o['px']/o['avg'])-W*o['we'] for o in r]);tr=np.array([o['t']<cutT for o in r])
print("baseline const MAE",abs(y[~tr]-np.median(y[tr])).mean(), np.percentile(y,[5,50,95]))
best=[]
for step in (4,):
  for span in(12,24,48,72,100,150,200,300,400,600,800):
    cache={c:lr_ema(c,span,step) for c in {o['coin'] for o in r}}
    x=np.array([cache[o['coin']][(o['t']-S0)//BAR//step-1] for o in r])*100
    k=tr.copy()
    for _ in range(10): a,b=np.polyfit(x[k],y[k],1);k=tr&(abs(y-a*x-b)<.25)
    e=y-a*x-b;print(step,span,f"slope {a:.3f} base {b:.3f} train med {np.median(abs(e[tr])):.3f} test med {np.median(abs(e[~tr])):.3f} 90% {np.percentile(abs(e[~tr]),90):.3f}")
