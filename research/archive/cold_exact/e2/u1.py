from st import *
import numpy as np
pn=[(f['time'],float(f['closedPnl']),float(f['fee'])) for f in fills]; tp=np.array([x[0] for x in pn]); g=np.array([x[1] for x in pn]); fe=np.array([x[2] for x in pn])
def dd(t,days,net=False):
    """(max-last) of realized pnl cumsum over the lookback, before time t"""
    b=np.searchsorted(tp,t); a=np.searchsorted(tp,t-days*864e5) if days<1e4 else 0
    c=(g[a:b]-(fe[a:b] if net else 0)).cumsum(); return c.max()-c[-1]
if __name__=='__main__':
    for o in O:
        if o['ty']=='0009':
            full=.526*o['bal']/o['px0']
            loss=o['q']*(o['avg']-o['px0'])
            print(T(o['t']),o['coin'],'bal %.0f'%o['bal'],'size/full %.3f'%(o['q']/full),'loss %.0f'%loss,' x=(D+loss)/(bal+D) by lookback:',' '.join('%d:%.4f'%(d,(dd(o['t'],d)+loss)/(o['bal']+dd(o['t'],d))) for d in (3,7,14,30,60,90,1e5)))
