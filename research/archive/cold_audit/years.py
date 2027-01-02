import sys,pickle,os,time
sys.path.insert(0,'/home/user/aa/research')
from cold import *
from multiprocessing import Pool
def idx(s):return int((np.datetime64(s,'ms').astype(int)-m['t0'])//BAR)
def setup():
    global m
    m=prepare(load());return m
ACC={**RULE,'first':.02,'funding':1e-4/32}
VAR={f'cap{c} {"cut" if u else "nocut"} {t}bp':{**ACC,'cap':c/500,'cut':u,'through':t/1e4} for c in(126,295,1032) for u in(True,False) for t in(0,5,10)}
VAR['vault sizes, as claimed']={**RULE,'funding':0.}
def spans():return {**{str(y):(idx(f'{y}-01-01'),idx(f'{y+1}-01-01')) for y in range(2022,2026)},'2026*':(idx('2026-01-01'),m['c'].shape[1]),'Feb-Nov1 26':(idx('2026-02-02'),m['c'].shape[1])}
def job(a):
    v,y,seed=a;s,e=SP[y];T,g,d=simulate(m,VAR[v],s,e,None if seed is None else np.random.default_rng(seed))
    w=min(T,key=lambda t:t[5]);return a,g,d,len(T),np.mean([t[3]>0 for t in T]),min(t[3] for t in T),w[5],m['coins'][w[2]],str(np.datetime64(m['t0']+w[0]*BAR,'ms'))[:10],max(t[1]-t[0]+1 for t in T)/96,sum(t[8]=='liquidated' for t in T),sum(t[8]=='no candles' for t in T)
