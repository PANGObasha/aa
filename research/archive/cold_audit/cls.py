from cmp import *
er=E['cs'];pos={c:i for i,c in enumerate(m['coins'])}
eb=np.array([pos.get(er[k],-1) for k in E['to']]);print('same top coin (bars)',np.mean(eb[S0:]==m['best'][S0:]))
g=lambda T,cs:[(t,cs[t[2]]) for t in T];B=g(E['To'],er)
q=dict(m);q['best']=np.maximum(eb,0);r=say('their OKX choice, my gate',simulate(q,{**RULE,'cap':1.14,'cut_share':.527/1.14},S0,N));print(overlap(g(r[0],m['coins']),B))
q2=dict(q);ix=[er.index(c) for c in m['coins']];q2['limit']=np.where(E['GOOD'][ix],m['c']/(1+E['DIST'][ix])*1.0195,0);q2['o']=m['o']
r=say('+ their gate (still checks next open)',simulate(q2,{**RULE,'cap':1.14,'cut_share':.527/1.14},S0,N));print(overlap(g(r[0],m['coins']),B))
i=np.flatnonzero(eb!=m['best']);i=i[i>S0];a=m['liquid'][eb[i],i];print('bars with different top:',len(i),'their top not in my 15:',np.mean(~a))
