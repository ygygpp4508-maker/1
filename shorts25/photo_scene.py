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
k = s.index("    # 3b ")
s = s[:i] + '''    B(PLAZA, {"eu": [0.0, 1.0, 345]}, look="nw_plaza_dusk+no_flags",
      do=[pose("eu", PHOTO, 0.0, keep=True), fc("eu", "determined")], props=[tower("crack")],
      shots=[sh(0, "eu", 0.32, "chest", -14, el=2, fov=50, **W)]),
    B(PLAZA, {}, look="nw_plaza_dusk+no_flags", props=[P("nw_rubble", 0.0, -20.0, 0, name="rb"), mk("cv", 0.0, -20.0, 0.0, 15.0, 9.0)],
      shots=[sh(0, "prop:cv", 0.26, "chest", 0, el=6, fov=50, **W)]),
    B(PRESSR, {"ed": [1.7, 4.0, 0], "ki": [-1.6, 4.4, 0]}, look=LIGHT, text="나는 신문 배달부 은찬.",
      do=[fc("ed", "laugh"), fc("ki", "laugh"), pose("ed", CHEER, 0.0, keep=True)], props=[P("nw_press_off", 0.0, -5.0, 0, name="pr")],
      shots=[sh(0, ["ed", "ki"], 0.30, "chest", 0, el=4, fov=50, **W)]),
''' + s[k:]
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "early_photo"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
