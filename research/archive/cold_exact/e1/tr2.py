from tr import *
import sys
for o,p in ev:
    if o['c'] in('LIT','ONDO') and o['t']>1794000000000:
        if o['c'] =='LIT' and ts(o['t'])>'11-15': k0t=[q for q in L if q['c']=='LIT' and q['ty']=='0003' and q['t']<o['t']][-1]['t1']
        else: k0t=p['t1']
        B,cl,lo,hi=series(o['c']);a=o['c0']/o['s0'];k0=k0t//60000-B;k=o['t']//60000-B
        mn=1e9;mx=0;print('\n',ts(o['t']),o['c'],'L0',ts(k0t),'pprice',a)
        for q in range(k0+1,k+2):
            if lo[q]<mn: mn=lo[q];mx=cl[q]
            else: mx=max(mx,hi[q])
            if q>k-14 or mx/mn>1.012: print(ts((q+B)*60000)[6:11],'min %.4f ret %.4f close/pp %.4f'%(mn/a-1,mx/mn-1,cl[q]/a-1),end=' | ')
