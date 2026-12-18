import json
tl=json.load(open('/root/work/s5/timeline.json'))
jobs=[];plan=[]
for i,(a,b) in enumerate(tl["spans"]):
    k={1:3,5:3,37:3}.get(i,max(1,round((b-a)/1.65)))
    for j in range(k):
        u=(j+0.5)/k
        out=f"/root/work/s5/prev/{i:02d}_{j}.png"
        jobs.append([i,u,out,540,960,12]); plan.append([i,j,k,a+(b-a)*j/k,a+(b-a)*(j+1)/k,out])
json.dump(jobs,open('/root/work/s5/jobs_prev.json','w')); json.dump(plan,open('/root/work/s5/plan_prev.json','w'))
print(len(jobs))
