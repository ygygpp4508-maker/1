# -*- coding: utf-8 -*-
"""썸네일 전용 장면: build_clip.py 의 첫 장면만 정면 구도로 바꿔 isle_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/isle_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
i = s.index("    # 1 ", s.index("BEATS = ["))
j = s.index("    # 2a ", i)
s = s[:i] + '''    B(BEACH, {"se": [2.0, 2.0, 40], "ka": [-2.0, 2.0, 320]}, look=DAY,
      do=[pose("se", ARMS_X, 0.0, keep=True), pose("ka", FIST, 0.0, keep=True), fc("se", "cold"), fc("ka", "grit")],
      props=[LINE, mk("view", 0.0, 2.0, -3.4, 9, 12)],
      shots=[sh(0, "prop:view", 1.0, "chest", 0, el=8, fov=46, **W)]),
''' + s[j:]
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "isle_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
