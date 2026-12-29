# -*- coding: utf-8 -*-
"""42편 세트B(zt_core, zt_plaza)와 소품(zt_crowd, zt_crowd_gasp, zt_crowd_laugh, zt_kids)을 엔진 위에 설치 (kk_kitb, sv_kita 필요). 여러 번 실행해도 안전.

    python zt_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "zt_kitb.py"), R)
for s in ("zt_core", "zt_plaza"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# zt looks B begin", "# zt looks B end", """
try:
    import zt_kitb as _ztb  # noqa: F401  (registers zt_core, zt_plaza looks)
except Exception as _e:
    print("zt_kitb:", _e)
""")
block(os.path.join(R, "kingdom_props.py"), "# zt crowd begin", "# zt crowd end", """
try:
    import zt_kitb as _ztbp
    BUILDERS.update(_ztbp.BUILDERS)
    SIZES.update(_ztbp.SIZES)
except Exception as _e:
    print("zt_crowd:", _e)
""")
print("zt sets B installed ->", sys.argv[1])
