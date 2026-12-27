# -*- coding: utf-8 -*-
"""37편 세트A(zr_plaza, zr_wall)를 엔진 위에 설치 (31편 kw_kita, 36편 fk_kita·fk_kitc 필요). 여러 번 실행해도 안전.

    python zr_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "zr_kita.py"), R)
for s in ("zr_plaza", "zr_wall"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# zr looks A begin", "# zr looks A end", """
try:
    import zr_kita as _zra  # noqa: F401  (registers zr_plaza / zr_wall looks)
except Exception as _e:
    print("zr_kita:", _e)
""")
print("zr sets A installed ->", sys.argv[1])
