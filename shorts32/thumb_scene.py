# -*- coding: utf-8 -*-
"""썸네일 전용 장면: beats.py 의 첫 장면만 정면 구도로 바꿔 king_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/king_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENE = '''    B(CL, {"hg": [0.0, 7.2, 0], "kd": [3.7, 3.4, 350], "c0": [-3.7, 3.4, 10], "c1": [2.2, -0.4, 0], "c3": [-2.2, -0.4, 0]}, look=CD,
      do=[kp("hg", {"arms.swing": (128, 128), "arms.raise": (-20, -20)}), fc("hg", "shock"), fc("kd", "fear"), kp("kd", FEAR), fc("c0", "scream"), kp("c0", FEAR), fc("c1", "shock"), fc("c3", "worried")],
      props=[mk("view", 0.0, 7.2, -1.6, 5.8, 9.8)],
      shots=[vshot(0, "view", size=0.80, el=0, fov=56)]),
'''
b = open(os.path.join(HERE, "beats.py"), encoding="utf8").read()
i = b.index("    # =", b.index("BEATS = ["))
b = b[:i] + SCENE + b[b.index("    # 2a ", i):]
tmp = "/tmp/thumb_beats.py"
open(tmp, "w", encoding="utf8").write(b)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
assert 'os.path.join(HERE, "beats.py")' in s
s = s.replace('os.path.join(HERE, "beats.py")', repr(tmp))
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "king_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
