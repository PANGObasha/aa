import years;from years import *
m=setup();years.m=m
if len(sys.argv)>1:years.spans=lambda:{y:(idx(f'{y}-01-01'),idx(f'{int(y)+1}-01-01')) for y in sys.argv[1].split(',')}
SP=years.SP=years.spans()
if __name__=='__main__':
    CV=['cap126 cut 0bp','cap295 cut 0bp','cap1032 cut 0bp','cap126 nocut 0bp']
    with Pool(4) as p:R=p.map(job,[(v,y,s) for v in CV for y in SP for s in range(120)],4)
    pickle.dump(R,open('run2.pkl','wb'));own={r[0][:2]:r for r in pickle.load(open('run1.pkl','rb'))}
    for v in CV:
        for y in SP:
            G=np.array([(r[1],r[2],r[6],r[9],r[3]) for r in R if r[0][:2]==(v,y)]);o=own[(v,y)]
            print(f"{v:18}{y:12} rule {o[1]:+.0%} dd {o[2]:.0%} | random median {np.median(G[:,0]):+.0%} [{np.percentile(G[:,0],10):+.0%},{np.percentile(G[:,0],90):+.0%}] dd med {np.median(G[:,1]):.0%} worst {G[:,1].max():.0%} trips {np.median(G[:,4]):.0f} longest med {np.median(G[:,3]):.0f}d | rule beats {np.mean(G[:,0]<o[1]):.0%}")
    b=m['coins'].index('BTC')
    for y,(s,e) in SP.items():
        c=m['c'][b,s:e];l=m['l'][b,s:e];print('BTC',y,f"{c[-1]/c[0]-1:+.0%} dd {np.max(1-l/np.fmax.accumulate(c)):.0%}")
