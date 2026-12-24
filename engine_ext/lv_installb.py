# -*- coding: utf-8 -*-
"""32편 세트B(lv_gorge·lv_swamp·lv_road)를 31편 엔진 위에 설치 (gp_kitc, mu_kita, mu_kitb, dr_kitb 필요). 여러 번 실행해도 안전.

    python lv_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "lv_kitb.py"), R)
for s in ("lv_gorge", "lv_swamp", "lv_road"):
    for e in (".py", ".json"):
        f = os.path.join(HERE, "setlib", s + e)
        if os.path.exists(f):
            shutil.copy(f, os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# lv looks B begin", "# lv looks B end", """
try:
    import lv_kitb as _lvb  # noqa: F401  (registers lv_gorge / lv_swamp / lv_road looks)
except Exception as _e:
    print("lv_kitb:", _e)
""")
print("lv sets B installed ->", sys.argv[1])
