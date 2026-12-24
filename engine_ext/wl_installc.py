# -*- coding: utf-8 -*-
"""34편 세트C(wl_room·wl_shop)를 34편 엔진 위에 설치 (gp_kitc, mu_kita, pk_kita 필요). 여러 번 실행해도 안전.

    python wl_installc.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "wl_kitc.py"), R)
for s in ("wl_room", "wl_shop"):
    for e in (".py", ".json"):
        p = os.path.join(HERE, "setlib", s + e)
        if os.path.exists(p):
            shutil.copy(p, os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# wl looks C begin", "# wl looks C end", """
try:
    import wl_kitc as _wlc  # noqa: F401  (registers wl_room / wl_shop looks)
except Exception as _e:
    print("wl_kitc:", _e)
""")
block(os.path.join(B, "core", "propinfo.py"), "# wl seats C begin", "# wl seats C end", """
SEATS["wl_room"] = {"hearth": (1.6, 1.0, 0.0, 1.2), "bed": (-4.65, -2.6, 0.0, 1.3)}
SURFACES["wl_room"] = {"table": (-1.5, -5.15, 1.5, -3.45, 1.5)}
SURFACES["wl_shop"] = {"bench": (-2.5, 0.6, 2.5, 2.4, 2.2)}
""")
print("wl sets C installed ->", sys.argv[1])
