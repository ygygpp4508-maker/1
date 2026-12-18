import sys, json; sys.path.insert(0,'/root/work/s5')
from shots import *
# usage: render_frames.py jobs.json  (list of [line, u, outpath, w, h, samples])
jobs=json.load(open(sys.argv[1]))
for i,u,out,w,h,smp in jobs:
    try:
        reset((w,h),samples=smp)
        SHOTS[i](u)
        render(out)
    except Exception as e:
        import traceback; traceback.print_exc(); print("FAIL",i,u)
