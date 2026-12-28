# -*- coding: utf-8 -*-
"""썸네일 전용 장면: beats.py 의 첫 장면만 정면 구도로 바꿔 shield_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/shield_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENE = '''    B(YA, {"sl3": [-1.0, 5.4, 6], "hp": [1.7, 2.6, 352]}, look=DAY,
      do=[fc("sl3", "laugh"), hold("sl3", "sd_hcloth", 0), ps("sl3", CLOTH), fc("hp", "shock"), ps("hp", {"arms.swing": (140, 140), "arms.raise": (30, 30), "head.nod": -2})],
      props=[P("sd_flash", 0.1, -1.6, 0.0, name="fl"), FULL(0.1, 4.0, -2.0, 6.0, 7.0)],
      shots=[vshot(0, size=0.60, el=7, fov=50)]),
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
