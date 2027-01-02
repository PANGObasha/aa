import sys; sys.path.insert(0,'.')
from em3 import *
import em2; em2.load=load2
for s in ((204,521),(200,520),(206,521),(300,360)):
    e=ev2(*s); cut=min(x[1] for x in e); bf=max(x[2] for x in e)
    print(s,'min at cut %.4f  max before %.4f'%(cut,bf)); [print('   ',x[0],'%.4f %.4f %.4f'%tuple(x[1:4])) for x in e]
