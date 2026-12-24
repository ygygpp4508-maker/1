# -*- coding: utf-8 -*-
"""33편 세트A(sv_ice·sv_yard)를 29편까지의 엔진 위에 설치 (yg_kita, yg_kitb 필요). 여러 번 실행해도 안전.

    python sv_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
for f in ("sv_kita.py",):
    shutil.copy(os.path.join(HERE, f), R)
for s in ("sv_ice", "sv_yard"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# sv looks A begin", "# sv looks A end", """
try:
    import sv_kita as _sva  # noqa: F401  (registers sv_ice / sv_yard looks)
except Exception as _e:
    print("sv_kita:", _e)
""")
print("sv sets A installed ->", sys.argv[1])
