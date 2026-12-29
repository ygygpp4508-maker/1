# -*- coding: utf-8 -*-
"""썸네일 전용 장면: beats.py 의 첫 장면만 정면 구도로 바꿔 culprit_thumb 클립을 만든다.
usage: python thumb_scene.py <engine_root> <voice_dir>
렌더:  SEG=0 python bounce/run.py clips/culprit_thumb/story.py --res 1080x1920 --samples 8 --quality final --frames 20-20 --sheet-only --out /tmp/thumb
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
SCENE = '''    O({"dr": [1.5, 3.4, 10], "hs": [-1.25, 5.6, 12]}, props=[FULL(0.12, 4.4, -1.75, 6.5, 7.6)],
      do=[fc("dr", "teary"), ps("dr", {**WRISTS, "arms.raise": (-10, -10)}), fc("hs", "shock"), hold("hs", "yr_hglass", 0), ps("hs", {**GLASS, "rarm.raise": 42, "head.nod": -2})],
      shots=[vshot(0, size=0.66, el=6, fov=50)]),
'''
b = open(os.path.join(HERE, "beats.py"), encoding="utf8").read()
i = b.index("    # 1 ", b.index("BEATS = ["))
b = b[:i] + SCENE + b[b.index("    # 2 ", i):]
tmp = "/tmp/thumb_beats.py"
open(tmp, "w", encoding="utf8").write(b)
s = open(os.path.join(HERE, "build_clip.py"), encoding="utf8").read()
assert 'os.path.join(HERE, "beats.py")' in s
s = s.replace('os.path.join(HERE, "beats.py")', repr(tmp))
sys.argv = ["build_clip.py", sys.argv[1], sys.argv[2], "culprit_thumb"]
exec(compile(s, os.path.join(HERE, "build_clip.py"), "exec"), {"__name__": "__main__", "__file__": os.path.join(HERE, "build_clip.py")})
