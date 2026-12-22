# -*- coding: utf-8 -*-
"""썸네일 전용 장면: build_clip.py 의 첫 장면만 정면 구도로 바꿔 grad_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/grad_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
i = s.index("    # 1 ", s.index("BEATS = ["))
j = s.index("    # 2a ", i)
s = s[:i] + '''    B(CLASS, {"ch": [2.3, 9.0, 345], "ro": [-2.3, 9.0, 15]}, look=CDAY,
      do=[fc("ch", "shock"), fc("ro", "fear"), pose("ch", SCARED, 0.0, keep=True), pose("ro", GUARD, 0.0, keep=True)],
      props=[board("gp_pic_a", z=5.2, y=4.0), mk("view", 0.0, 7.0, 0.0, 9.4, 14.0)],
      shots=[sh(0, "prop:view", 0.72, "chest", 0, el=2, fov=50, **W)]),
''' + s[j:]
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "grad_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
