# -*- coding: utf-8 -*-
"""37편 세트B(zr_light, zr_cliff)를 33편 이후 엔진(sv_kita, gp_kitc, mu_kitc) 위에 설치. 여러 번 실행해도 안전.

    python zr_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "zr_kitb.py"), R)
for s in ("zr_light", "zr_cliff"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# zr looks B begin", "# zr looks B end", """
try:
    import zr_kitb as _zrb  # noqa: F401  (registers zr_light, zr_cliff looks)
except Exception as _e:
    print("zr_kitb:", _e)
""")
block(os.path.join(B, "core", "propinfo.py"), "# zr seats B begin", "# zr seats B end", """
SEATS["zr_light"] = {"bed": (5.3, 0.2, 70.0, 1.6)}
""")
print("zr sets B installed ->", sys.argv[1])
