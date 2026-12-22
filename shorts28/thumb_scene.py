# -*- coding: utf-8 -*-
"""썸네일 전용 장면: build_clip.py 의 첫 장면만 정면 구도로 바꿔 pirate_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/pirate_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
i = s.index("    # 1 ", s.index("BEATS = ["))
j = s.index("    # 2a ", i)
s = s[:i] + '''    B(VF, {"ma": [1.9, 6.0, 0]}, look=VFL,
      do=[fc("ma", "shock"), pose("ma", SCARED, 0.0, keep=True)],
      props=[P("pk_note_big", 0.0, 5.0, 5.7, name="nt", scale=0.86), P("pk_chest_open", -2.2, 6.0, 0, name="ch", scale=0.8), mk("view", 0.0, 5.0, 0.0, 9.4, 14.0)],
      shots=[sh(0, "prop:view", 0.72, "chest", 0, el=2, fov=50, **W)]),
''' + s[j:]
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "pirate_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
