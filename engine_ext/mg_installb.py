# -*- coding: utf-8 -*-
"""32편 세트B(mg_hall·mg_stairs)를 31편 엔진 위에 설치 (gp_kitc, dr_kitb 필요). 여러 번 실행해도 안전.

    python mg_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "mg_kitb.py"), R)
for s in ("mg_hall", "mg_stairs"):
    for e in (".py", ".json"):
        f = os.path.join(HERE, "setlib", s + e)
        if os.path.exists(f):
            shutil.copy(f, os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# mg looks B begin", "# mg looks B end", """
try:
    import mg_kitb as _mgb  # noqa: F401  (registers mg_hall / mg_stairs looks)
except Exception as _e:
    print("mg_kitb:", _e)
""")
print("mg sets B installed ->", sys.argv[1])
