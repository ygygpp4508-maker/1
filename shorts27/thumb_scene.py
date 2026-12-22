# -*- coding: utf-8 -*-
"""썸네일 전용 장면: build_clip.py 의 첫 장면만 정면 구도로 바꿔 achoo_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/achoo_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
i = s.index("    # 1 ", s.index("BEATS = ["))
j = s.index("    # 2 ", i)
s = s[:i] + '''    B(STREET, {"d3": [0.0, 10.0, 0], "d5": [2.3, 6.0, 355], "d6": [-2.3, 6.0, 5]}, look=SD,
      do=[fc("d3", "scream"), pose("d3", {"torso.pitch": 10, "head.nod": 2, "arms.swing": (6, 6), "arms.raise": (13, 13)}, 0.0, keep=True), fc("d5", "shock"), fc("d6", "awe"),
          pose("d5", CHEER, 0.0, keep=True), pose("d6", CHEER, 0.0, keep=True)],
      props=[P("ac_pollen", 0.0, 0.0, 0, name="pl"), mk("view", 0.0, 8.0, -2.5, 6.4, 9.4)],
      shots=[sh(0, "prop:view", 0.80, "chest", 0, el=0, fov=48, **W)]),
''' + s[j:]
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "achoo_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
