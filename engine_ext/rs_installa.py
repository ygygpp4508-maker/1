# -*- coding: utf-8 -*-
"""35편 세트A(rs_gate, rs_home)를 29편까지의 엔진 위에 설치 (yg_kita, yg_kitb 필요). 여러 번 실행해도 안전.

    python rs_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
for f in ("rs_kita.py",):
    shutil.copy(os.path.join(HERE, f), R)
for s in ("rs_gate", "rs_home"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# rs looks A begin", "# rs looks A end", """
try:
    import rs_kita as _rsa  # noqa: F401  (registers rs_gate / rs_home looks)
except Exception as _e:
    print("rs_kita:", _e)
""")
block(os.path.join(B, "core", "propinfo.py"), "# rs seats A begin", "# rs seats A end", """
SEATS["rs_home"] = {"bed": (-4.9, -3.35, 0.0, 1.5)}
""")
print("rs sets A installed ->", sys.argv[1])
