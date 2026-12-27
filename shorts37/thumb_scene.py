# -*- coding: utf-8 -*-
"""썸네일 전용 장면: beats.py 의 첫 장면만 정면 구도로 바꿔 zero_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/zero_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENE = '''    B(PZ, {"yo": [0.0, 4.6, 0], "lk": [2.9, 2.2, 12], "pr": [-2.9, 2.2, 348]}, look=GOLD,
      do=[fc("yo", "flustered"), pose("yo", SHRUG_S, 0.0, keep=True), fc("lk", "shock"), fc("pr", "shock"), pose("lk", SPREAD, 0.0, keep=True), pose("pr", SPREAD, 0.0, keep=True)],
      props=[P("zr_m_0000", 0.0, -3.4, 0.0, name="mt", scale=1.75), P("zr_zeros_pile", 0.0, 0.6, 0.0, name="zp"), FULL(0.0, 0.6, 0.0, 9.0, 11.0)],
      shots=[vshot(0, size=0.70, el=4, fov=50)]),
'''
b = open(os.path.join(HERE, "beats.py"), encoding="utf8").read()
i = b.index("    # 1 ", b.index("BEATS = ["))
b = b[:i] + SCENE + b[b.index("    # 2 ", i):]
tmp = "/tmp/thumb_beats.py"
open(tmp, "w", encoding="utf8").write(b)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
assert 'os.path.join(HERE, "beats.py")' in s
s = s.replace('os.path.join(HERE, "beats.py")', repr(tmp))
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "zero_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
