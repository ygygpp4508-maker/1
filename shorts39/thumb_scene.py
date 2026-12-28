# -*- coding: utf-8 -*-
"""썸네일 전용 장면: beats.py 의 첫 장면만 정면 구도로 바꿔 shield_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/shield_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENE = '''    B(BR, {"br": [1.2, 4.0, 352], "so": [-1.7, 6.2, 14]}, look=BD,
      do=[fc("br", "sleep"), ps("br", {**ARMS_X, "head.nod": 0}), fc("so", "scream"), hold("so", "sd_hswordbent", 0), ps("so", {"rarm.swing": 96, "rarm.raise": 20, "larm.swing": 120, "larm.raise": 34})],
      props=[P("sd_wall", 0.0, -0.4, 0.0, name="wl"), FULL(0.0, 4.0, -2.4, 7.0, 7.6)],
      shots=[vshot(0, size=0.60, el=4, fov=50)]),
'''
b = open(os.path.join(HERE, "beats.py"), encoding="utf8").read()
i = b.index("    # 1 ", b.index("BEATS = ["))
b = b[:i] + SCENE + b[b.index("    # 2 ", i):]
tmp = "/tmp/thumb_beats.py"
open(tmp, "w", encoding="utf8").write(b)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
assert 'os.path.join(HERE, "beats.py")' in s
s = s.replace('os.path.join(HERE, "beats.py")', repr(tmp))
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "shield_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
