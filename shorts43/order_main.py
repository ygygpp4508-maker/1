# 본 렌더 순서: 긴 장면은 30장 안팎 조각으로 나눔. usage: python order_main.py <판번호> [장면,장면...]  -> 표준 출력
import sys, os
C='/home/user/e43/eng/bounce/clips/lv1_guild'; sys.path.insert(0,'/home/user/e43/eng/bounce/tools')
import plan_story
FPS,SEGS,frames_of,_=plan_story.load(C)
v=sys.argv[1]; only=set(map(int,sys.argv[2].split(','))) if len(sys.argv)>2 else None
out=[]; tot=0
for i,(nm,t0,t1,*_r) in enumerate(SEGS):
    if only is not None and i not in only: continue
    a,b=frames_of(t0,t1); n=b-a; tot+=n
    if n>44:
        k=max(2,round(n/28)); e=[round(n*j/k) for j in range(k+1)]
        out+=[(e[j+1]-e[j],'%d_%d-%d.%s'%(i,e[j]+1,e[j+1],v)) for j in range(k)]
    else: out.append((n,'%d.%s'%(i,v)))
out.sort(key=lambda x:-x[0]); print('\n'.join(o for _,o in out)); print(tot,len(out),file=sys.stderr)
