# -*- coding: utf-8 -*-
"""29편 세트A(yg_broth·yg_pepper)를 28편까지의 엔진 위에 설치 (mu_kita, mu_kitc, mu_kitb, dr_kitb 필요). 여러 번 실행해도 안전.

    python yg_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
for f in ("yg_kita.py",):
    shutil.copy(os.path.join(HERE, f), R)
for s in ("yg_broth", "yg_pepper"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# yg looks A begin", "# yg looks A end", """
try:
    import yg_kita as _yga  # noqa: F401  (registers yg_broth / yg_pepper looks)
except Exception as _e:
    print("yg_kita:", _e)
""")
print("yg sets A installed ->", sys.argv[1])
