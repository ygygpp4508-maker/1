# -*- coding: utf-8 -*-
"""썸네일 전용 장면: beats.py 의 첫 장면만 정면 구도로 바꿔 used_dragon_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/used_dragon_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENE = '''    B(FD, {"mj": [0.0, 1.0, 0]}, look=DUSK,
      do=[fc("mj", "scream"), pose("mj", SCARED, 0.0, keep=True)],
      props=[mon("ud_mon_snort", y=-16.0), mk("view", 0.0, 0.0, 0.0, 9.6, 15.0)],
      shots=[vshot(0, "view", size=0.66, el=0, fov=52)]),
'''
b = open(os.path.join(HERE, "beats.py"), encoding="utf8").read()
i = b.index("    # 1 ", b.index("BEATS = ["))
b = b[:i] + SCENE + b[b.index("    # 2a ", i):]
tmp = "/tmp/thumb_beats.py"
open(tmp, "w", encoding="utf8").write(b)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
assert 'os.path.join(HERE, "beats.py")' in s
s = s.replace('os.path.join(HERE, "beats.py")', repr(tmp))
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "used_dragon_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
