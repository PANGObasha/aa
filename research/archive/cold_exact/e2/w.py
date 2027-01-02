"""All spells with exposure >= 0.70: every position change, realised and unexplained sells."""
from st import *
E=[];cur={};
b=0
for o in O:
    we_after=(o['pos']+(o['q'] if o['side']=='B' else -o['q']))*o['avg']/o['bal']
    o['we2']=((o['pos']*o['avg']+o['n']) if o['side']=='B' else (o['pos']-o['q'])*o['avg'])/o['bal']
S=[];on={}
for o in O:
    c=o['coin']
    if o['we2']>=.70 and c not in on: on[c]=[]
    if c in on:
        on[c].append(o)
        if o['we2']<.70: S.append(on.pop(c))
S+=list(on.values())
if __name__=='__main__':
    for s in S:
        print('---',s[0]['coin'],T(s[0]['t']),'->',T(s[-1]['t2']),'%.1fh'%((s[-1]['t2']-s[0]['t'])/36e5))
        for o in s: print('  ',T(o['t']),o['ty'] or 'none',o['side'],'px %.6g'%o['px'],'vs avg %+.2f%%'%(100*(o['px']/o['avg']-1) if o['avg'] else 0),'we %.4f>%.4f'%(o['we'],o['we2']),'pnl %.0f'%o['pnl'],'tk' if o['taker'] else '')
