# -*- coding: utf-8 -*-
"""썸네일 전용 장면: build_clip.py 의 첫 장면만 정면 구도로 바꿔 door_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/door_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
i = s.index("    # 1 ", s.index("BEATS = ["))
j = s.index("    # 2 ", i)
s = s[:i] + '''    B(HOME, {"jo": [1.7, 1.4, 350]}, look="dr_home_day",
      do=[pose("jo", SHRUG, 0.0, keep=True), fc("jo", "shock")],
      props=[door("white", "wide_ice", 0.0, -3.0), peng("flap", -1.7, 1.8, 10), mk("view", 0.0, 2.0, -3.4, 9, 12)],
      shots=[sh(0, "prop:view", 1.0, "chest", 0, el=4, fov=50, **W)]),
''' + s[j:]
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "door_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
