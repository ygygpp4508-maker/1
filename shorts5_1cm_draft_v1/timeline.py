import json
from lines import L
d=json.load(open('/root/work/s5/vo/info.json'))['dur']
TOTAL=165.0
LEAD=0.8; TAIL=2.6
# extra dramatic pause after line i (seconds, on top of base gap)
EXTRA={3:0.5,4:0.6,8:0.0,17:0.3,21:0.3,22:0.4,23:0.3,27:0.6,28:0.5,29:0.4,30:0.6,31:1.0,32:1.0,36:0.8,40:0.4,42:0.8,43:0.3,44:0.3}
base=(TOTAL-LEAD-TAIL-sum(d)-sum(EXTRA.values()))/(len(d)-1)
starts=[];t=LEAD
for i,x in enumerate(d):
    starts.append(t); t+=x
    if i<len(d)-1: t+=base+EXTRA.get(i,0)
# shot spans: each line's shot starts at its VO start (first at 0) and ends at next start
spans=[]
for i in range(len(d)):
    a=0.0 if i==0 else starts[i]-min(0.25,base/2)
    b=TOTAL if i==len(d)-1 else starts[i+1]-min(0.25,base/2)
    spans.append((a,b))
json.dump({"starts":starts,"dur":d,"spans":spans,"total":TOTAL},open('/root/work/s5/timeline.json','w'))
if __name__=="__main__":
    print("base gap",round(base,3),"end",round(t,2))
