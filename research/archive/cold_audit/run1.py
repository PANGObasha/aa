import years;from years import *
m=setup();years.m=m;SP=years.SP=spans() if len(sys.argv)<2 else {y:(idx(f'{y}-01-01'),idx(f'{int(y)+1}-01-01')) for y in sys.argv[1].split(',')}
if __name__=='__main__':
    print(m['c'].shape,flush=True)
    with Pool(4) as p:R=p.map(job,[(v,y,None) for v in VAR for y in SP],4)
    pickle.dump(R,open('run1.pkl','wb'))
    for a,g,d,n,w,wt,wo,c,dt,lg,lq,nc in R:print(f"{a[0]:26}{a[1]:12} {g:+7.1%} dd {d:4.0%} n={n:4} win {w:.1%} worst trip {wt:+.1%} open {wo:+.1%} {c} {dt} longest {lg:.1f}d liq {lq} nocandles {nc}")
