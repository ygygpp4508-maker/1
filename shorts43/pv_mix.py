# 미리보기 프레임 고르기: 본 렌더(통째 mp4) > 최신 시험(/tmp/pv3) > 공유 폴더 pv. 장면마다 한 장, 60프레임 이상이면 두 장. -> /tmp/pvp/<장면>/frames
import glob, os, shutil, subprocess, sys
sys.path.insert(0,'/home/user/e43/eng/bounce/tools'); import plan_story
C='/home/user/e43/eng/bounce/clips/lv1_guild'; P=glob.glob('/mnt/project-files/43편*')[0]
F,S,f,_=plan_story.load(C); shutil.rmtree('/tmp/pvp',ignore_errors=True); tot=0; src={}
for i,s in enumerate(S):
    a,b=f(s[1],s[2]); n=b-a; d='/tmp/pvp/%d/frames'%i; os.makedirs(d)
    m=[p for p in (f'{P}/render/fix/seg_{i:02d}.mp4',f'{P}/render/seg_{i:02d}.mp4') if os.path.exists(p)]
    if m and i not in (13,35,58,79):
        for k in ([n//5,n*6//10] if n>=60 else [n*6//10]): subprocess.run(['ffmpeg','-v','error','-y','-i',m[0],'-vf','select=eq(n\\,%d)'%k,'-frames:v','1','%s/%04d.png'%(d,k+1)],check=True); tot+=1
        src[i]='main'; continue
    l=sorted(glob.glob('/tmp/pv3/%d/frames/*.png'%i)); src[i]='pv3'
    if not l: l=sorted(glob.glob(f'{P}/work/pv/{i}/*.png')); src[i]='pv'
    l=[l[0],l[-1]] if n>=60 and len(l)>1 else [l[len(l)//2]]
    for p in l: shutil.copy(p,d); tot+=1
print(tot,{k:sum(v==k for v in src.values()) for k in set(src.values())})
