# -*- coding: utf-8 -*-
"""썸네일 전용 장면: beats.py 의 첫 장면만 정면 구도로 바꿔 fake_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/fake_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENE = '''    B(HL, {"sb": [0.0, 5.4, 0], "cp": [2.3, 1.4, 0], "pm": [-2.3, 1.4, 0], "dr": [3.7, 2.8, 0], "sg": [-3.7, 2.8, 0], "br": [-1.9, 5.0, 0]}, look=EVE,
      do=[fc("sb", "fear"), pose("sb", SCARED, 0.0, keep=True), *fcs("neutral", "cp", "pm", "dr", "sg"), fc("br", "smile"), *[pose(w, STIFF, 0.0, keep=True) for w in ("cp", "pm", "dr", "sg", "br")]],
      props=[br_at(0.0, 5.4, 3.45), mk("view", 0.0, 3.6, -3.6, 7.0, 9.4)],
      shots=[vshot(0, "view", size=0.66, el=3, fov=52)]),
'''
b = open(os.path.join(HERE, "beats.py"), encoding="utf8").read()
i = b.index("    # 1 ", b.index("BEATS = ["))
b = b[:i] + SCENE + b[b.index("    # 2 ", i):]
tmp = "/tmp/thumb_beats.py"
open(tmp, "w", encoding="utf8").write(b)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
assert 'os.path.join(HERE, "beats.py")' in s
s = s.replace('os.path.join(HERE, "beats.py")', repr(tmp))
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "fake_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
