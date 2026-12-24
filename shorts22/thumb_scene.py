# -*- coding: utf-8 -*-
"""썸네일 전용 장면: build_clip.py 의 27장면만 정면 구도로 바꿔 clean_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=26 python bounce/run.py clips/clean_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
i = s.index("    # 27 ", s.index("BEATS = ["))
j = s.index("    # 28 ", i)
s = s[:i] + '''    B(ST, {"wo": [0.0, 13.0, 0]}, look=NIGHT,
      do=[hold("wo", "mop", 0), pose("wo", STAND_MOP, 0.0, keep=True), fc("wo", "determined")],
      props=[tear(), boss(), mk("view", 0.0, 13.0, -5.8, 9, 12)],
      shots=[sh(0, "prop:view", 1.0, "chest", 0, el=-13, fov=66, **W)]),
''' + s[j:]
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "clean_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
