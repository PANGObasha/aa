from bal import *
# orders grouped from fills by oid; before/after cost for entry types
from collections import OrderedDict
def s0(): pass
O=OrderedDict();sz={};co={}
for f in F:
    c=f['coin'];q=float(f['sz']);p=float(f['px']);ty=(f.get('cloid') or 'none0000')[2:6];k=(f['oid'])
    if abs(float(f['startPosition']))<1e-9: sz[c]=0;co[c]=0
    if k not in O: O[k]=dict(t=f['time'],c=c,ty=ty,side=f['side'],q=0,n=0,s0=sz.get(c,0),c0=co.get(c,0),cr=f['crossed'],pmin=p,pmax=p)
    o=O[k]
    if f['side']=='B': co[c]=co.get(c,0)+q*p;sz[c]=sz.get(c,0)+q
    elif sz.get(c,0)>1e-12: co[c]*=max(0,sz[c]-q)/sz[c];sz[c]-=q
    o['q']+=q;o['n']+=q*p;o['s1']=sz.get(c,0);o['c1']=co.get(c,0);o['t1']=f['time'];o['pmin']=min(o['pmin'],p);o['pmax']=max(o['pmax'],p)
if __name__=='__main__':
    for o in O.values():
        if o['ty'] in('0003','0005','0006','0002'):
            b=raw(o['t']-1);print(time.strftime('%m-%d %H:%M:%S',time.gmtime(o['t']/1e3)),o['ty'],o['c'],'q %.6g px %.6g lot %.1e'%(o['q'],o['n']/o['q'],step(o['c'])*o['pmax']/b),'WE0 %.6f WE1 %.6f'%(o['c0']/b,o['c1']/b),'ddf %.3f'%(o['q']/max(o['s0'],1e-9)),'%.0fs'%((o['t1']-o['t'])/1e3))
