from vol5 import *
P=prep('dec')
print(score(P,380.4,.01492,34.55,5.838,show=True))
r=[]
for s in (.014915,.014918,.01492,.014922,.014925):
  for n in (380.3,380.35,380.38,380.4,380.42,380.45,380.5,380.6):
    for dv in (-.01,-.005,0,.005,.01):
      for sw in (.087101,.08710296,.087105):
        vw=round(.01492*34.55/s+dv-(.01492/s-1)*-30*0 if 0 else (.01492*34.55)/s+dv,4); r.append((score(P,n,s,vw,sw/s),s,n,vw,sw))
r.sort(reverse=True);print(*r[:25],sep='\n')
