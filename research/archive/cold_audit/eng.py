import sys,pickle
sys.path[:0]=['/tmp/claude-0/s/215243093013/scratchpad/c1']
src=open('/home/user/aa/research/archive/cold_entries/sim3.py').read().split("for nm,a,b in(('ALL'")[0]
exec(src)
T,g,d=runs(base,.0195,S0,N);print('RULE',g,d,len(T),np.mean([x[3]>0 for x in T]))
RKo=rk(okv);to=np.where((RKo<15)&GOOD,LS[180],-1).argmax(0);To,g,d=runs(to,.0195,S0,N);print('RULE okx vol',g,d,len(To))
pickle.dump(dict(cs=cs,ok=ok,T0=T0,N=N,S0=S0,MID=MID,T=T,To=To,base=base,to=to,GOOD=GOOD,DIST=DIST,U4=U4,Lh=Lh,F=F,K={cs[k]:K[cs[k]] for k in ok}),open('/tmp/claude-0/s/215243093013/scratchpad/a2/eng.pkl','wb'))
