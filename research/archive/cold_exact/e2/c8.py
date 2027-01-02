import contextlib,io
with contextlib.redirect_stdout(io.StringIO()):
    from c7 import *
AF=np.array(AF)
d0=run(.01346,.00463,A=AF); K=np.where(abs(d0)<=1)[0]; tt=[float('%.10g'%x) for x in t]
def cnt(s,e,L,idx): return sum(close_px(AF[i],w[i],tt[i],s,e,L)==round(p[i],10) or abs(close_px(AF[i],w[i],tt[i],s,e,L)-p[i])<tt[i]/10 for i in idx)
if __name__=='__main__':
    last=[i for i in K if X[i][4]>1796083200000-0]  # from 1 Dec
    last2=[i for i in range(len(X)) if X[i][4]>=1796083200000]
    print('n',len(K),'dec',len(last),T(X[last[0]][4]))
    for L in (1.2,1.24,1.248,1.25,1.26,1.3):
        print(L,sorted(((cnt(.01346,e,L,K),round(e,6)) for e in np.arange(.0042,.0051,.00004)),reverse=True)[:3])
    print('s scan',[(round(s,7),cnt(s,.00463,1.248,K)) for s in np.arange(.013455,.013466,.000001)])
    print('e scan',[(round(e,7),cnt(.01346,e,1.248,K)) for e in np.arange(.00454,.00472,.00001)])
    print('dec s',[(round(s,7),cnt(s,.00463,1.248,last)) for s in np.arange(.01345,.01347,.000002)])
    print('dec e',[(round(e,7),cnt(.01346,e,1.248,last)) for e in np.arange(.0044,.0049,.00002)])
    for m in range(2,13):
        k=[i for i in range(len(X)) if mon[i]==m]; print(m,len(k),'exact',int((d0[k]==0).sum()))
