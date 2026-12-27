# -*- coding: utf-8 -*-
"""35편 세트B(lg_alley)를 33편 엔진(sv_kita, gp_kitc) 위에 설치. 여러 번 실행해도 안전.

    python lg_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "lg_kitb.py"), R)
for s in ("lg_alley",):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# lg looks B begin", "# lg looks B end", """
try:
    import lg_kitb as _lgb  # noqa: F401  (registers lg_alley looks)
except Exception as _e:
    print("lg_kitb:", _e)
""")
print("lg sets B installed ->", sys.argv[1])
