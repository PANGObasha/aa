import pickle,numpy as np
o=pickle.load(open('one2.pkl','rb'));print(len(o))
a=np.array([[t[3],u[3],t[1]-t[0],u[1]/15,t[6],u[6],t[5],u[5],t[4]] for t,u in o])
C=np.array([t[7]>0 for t,u in o])
for n,s in(('deep >0.3',C),('rest',~C)):
    b=a[s];print(n,len(b),'sum 15m',b[:,0].sum().round(4),'sum 1m',b[:,1].sum().round(4),'mean diff bp of equity',(1e4*(b[:,1]-b[:,0]).mean()).round(2),'same buys',np.mean(b[:,4]==b[:,5]).round(3),'exit same 15m bar',np.mean(b[:,2]==np.floor(b[:,3])).round(3),'1m earlier',np.mean(np.floor(b[:,3])<b[:,2]).round(3),'1m later',np.mean(np.floor(b[:,3])>b[:,2]).round(3),'win',np.mean(b[:,0]>0),np.mean(b[:,1]>0),'ended open in 1m',sum(u[8]=='end' for (t,u),z in zip(o,s) if z))
d=sorted(o,key=lambda x:-abs(x[0][3]-x[1][3]))[:6]
for t,u in d:print(t[0],t[1]-t[0],u[1]/15,round(t[3],4),round(u[3],4),t[6],u[6],t[7],u[7],t[8],u[8])
