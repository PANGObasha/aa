from c6 import *
fl=lambda a,d: math.floor(a*10**int(d)+1e-7)/10**int(d)
VV={'floor':[fl(a,d) for a,d in zip(A0,dec)],'floor+1':[fl(a,d+1) for a,d in zip(A0,dec)],'floorsig6':[fl(a,d) for a,d in zip(A0,sg)],'floorsig5':[fl(a,d-1) for a,d in zip(A0,sg)],'ceil':[fl(a,d)+10.0**-int(d) for a,d in zip(A0,dec)]}
AF=VV['floor']
if __name__=='__main__':
    for n in VV:
        d=run(.01346,.00463,A=VV[n]); print(n,(d==0).sum(),collections.Counter(d).most_common(6))
    d1=run(.01346,.00463);d=run(.01346,.00463,A=AF)
    print('either',((d==0)|(d1==0)).sum())
    for i in np.where((d!=0)&(d1!=0))[0][-60:]: print(T(X[i][4]),X[i][5],'we %.4f'%w[i],X[i][0],p[i],d1[i],d[i],t[i],'qpos %.3f'%(X[i][6]/X[i][7]))
