# -*- coding: utf-8 -*-
"""썸네일 전용 장면: build_clip.py 의 첫 장면만 정면 구도로 바꿔 early_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/early_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
i = s.index("    # 1 ", s.index("BEATS = ["))
j = s.index("    # 2 ", i)
s = s[:i] + '''    B(PLAZA, {"eu": [0.0, 2.0, 0]}, look=DUSK,
      do=[hold("eu", "nw_hand_top", 0), pose("eu", READ2, 0.0, keep=True), fc("eu", "shock"), look("eu", 0, -12, 0.0)],
      props=[mk("pf", 0.75, 2.0, 0.0, 3.8, 5.6), tower("crack")],
      shots=[sh(0, "prop:pf", 0.46, "chest", -8, el=0, fov=52, **W)]),
''' + s[j:]
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "early_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
