from st import *
print('08/09 orders')
for o in O:
    if o['ty'] in('0008','0009','0006'):
        print(T(o['t']),T(o['t2'])[6:14],o['ty'],o['coin'],'pos',round(o['pos'],4),'avg %.5g we %.4f bal %.0f'%(o['avg'],o['we'],o['bal']),'px0 %.6g %+.2f%%'%(o['px0'],100*(o['px0']/o['avg']-1) if o['avg'] else 0),'q',round(o['q'],4),'q*avg/bal %.4f q*px0/bal %.4f'%(o['q']*o['avg']/o['bal'],o['q']*o['px0']/o['bal']),'pnl %.0f'%o['pnl'],'taker',o['taker'],o['fills'],o['oid'],'npos',o['npos'])
