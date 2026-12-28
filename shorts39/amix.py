import sys,os,json,subprocess
sys.path.insert(0,"/home/user/e39/eng/bounce/tools")
import plan_story, foley, re
clip="/home/user/e39/eng/bounce/clips/hundred_shields"
src=open("/home/user/e39/eng/bounce/tools/story_render.py").read()
db="21"
FPS,SEGS,frames_of,_=plan_story.load(clip)
sfx=[];prev=None
for i,(n,t0,t1,s,fn) in enumerate(SEGS):
    f0,f1=frames_of(t0,t1)
    b=json.load(open(f"{clip}/segs/{i}/bake.json")); base=f0/FPS
    assert len(b['frames'])==f1-f0,(i,len(b['frames']),f1-f0)
    fx,_b=foley.segment(b,base,s,prev); sfx+=fx; prev=s
    for e in b.get("effects",[]):
        if e["kind"]=="sfx": sfx.append([round(base+e["t"],3),e["name"],e.get("gain",1.0),e.get("dur")])
sfx.sort(key=lambda e:e[0])
json.dump(sfx,open(clip+"/sfx.json","w")); json.dump([],open(clip+"/amb.json","w"))
tm=json.load(open(clip+"/timings.json"))
import glob
m=[p for p in ("/home/user/e39/eng/audio_tools/mix.py","/home/user/e39/eng/bounce/audio_tools/mix.py") if os.path.exists(p)][0]
subprocess.run([sys.executable,m,"%.3f"%tm["duration"]],cwd=clip,check=True,env=dict(os.environ,MUSIC_DB=db))
print(len(sfx),"sfx",tm["duration"],db)
