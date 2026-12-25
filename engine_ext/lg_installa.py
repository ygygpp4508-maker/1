# -*- coding: utf-8 -*-
"""35편 세트A(lg_room)를 29편까지의 엔진 위에 설치 (yg_kita, yg_kitb 필요). 여러 번 실행해도 안전.

    python lg_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
for f in ("lg_kita.py",):
    shutil.copy(os.path.join(HERE, f), R)
for s in ("lg_room",):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# lg looks A begin", "# lg looks A end", """
try:
    import lg_kita as _lga  # noqa: F401  (registers lg_room looks)
except Exception as _e:
    print("lg_kita:", _e)
""")
block(os.path.join(B, "core", "propinfo.py"), "# lg seats A begin", "# lg seats A end", """
SEATS["lg_room"] = {"bed": (4.7, -3.75, 0.0, 1.5)}
""")
print("lg sets A installed ->", sys.argv[1])
