import sys,json,time;sys.path.insert(0,'/home/user/aa/research')
from hl import info
end=int(time.time()*1000)
for c in sys.argv[2:]:
    iv=sys.argv[1]; n={'1h':3600e3,'1m':60e3,'5m':300e3,'15m':900e3}[iv]
    r=info({'type':'candleSnapshot','req':{'coin':c,'interval':iv,'startTime':int(end-5000*n),'endTime':end}})
    json.dump(r,open(f'hl{iv}/{c}.json','w'));print(c,len(r))
