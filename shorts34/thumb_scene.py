# -*- coding: utf-8 -*-
"""썸네일 전용 장면: beats.py 의 첫 장면만 정면 구도로 바꿔 lock_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/lock_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENE = '''    B(DO, {"jb": [1.5, 3.2, 344], "gr": [-2.9, 0.2, 14], "kd": [2.9, -0.4, 350]}, look=NAJAR,
      do=[fc("jb", "shock"), pose("jb", {"larm.swing": 76, "larm.raise": 20, "rarm.swing": 16, "rarm.raise": 40}, 0.0, keep=True),
          fc("gr", "wink"), pose("gr", {"rarm.swing": 92, "rarm.raise": -24}, 0.0, keep=True), fc("kd", "flustered"), pose("kd", {"arms.swing": (56, 56), "arms.raise": (-12, -12)}, 0.0, keep=True)],
      props=[P("wl_lock_h", -1.5, 4.6, 1.2, name="lk", scale=2.3), mk("view", 0.0, 3.2, -4.4, 7.0, 9.4)],
      shots=[vshot(0, "view", size=0.66, el=3, fov=52)]),
'''
b = open(os.path.join(HERE, "beats.py"), encoding="utf8").read()
i = b.index("    # 1 ", b.index("BEATS = ["))
b = b[:i] + SCENE + b[b.index("    # 2a ", i):]
tmp = "/tmp/thumb_beats.py"
open(tmp, "w", encoding="utf8").write(b)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
assert 'os.path.join(HERE, "beats.py")' in s
s = s.replace('os.path.join(HERE, "beats.py")', repr(tmp))
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "lock_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
