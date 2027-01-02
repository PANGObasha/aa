import contextlib,io,sys
with contextlib.redirect_stdout(io.StringIO()):
    from tr import *
def show(c,a,b,av,every=1):
    import datetime as dt
    ms=lambda s:int(dt.datetime.strptime('2026-'+s,'%Y-%m-%d %H:%M').replace(tzinfo=dt.timezone.utc).timestamp()*1000)
    R,st=cand(c,ms(a));M=0
    for t,o,h,l,cl in R:
        if ms(a)<=t<=ms(b):
            if h>M: M=h;m=cl
            else: m=min(m,l)
            if (t//60000)%every==0 or h==M: print(T(t)[:11],o,h,l,cl,'| h %+.2f l %+.2f c %+.2f | M %+.2f R %.2f'%tuple(100*x for x in(h/av-1,l/av-1,cl/av-1,M/av-1,1-m/M)))
if __name__=='__main__':
    print('ONDO');show('ONDO','12-22 16:42','12-22 22:40',.160166,10)
