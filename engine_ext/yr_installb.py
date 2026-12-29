# -*- coding: utf-8 -*-
"""41편 세트B(yr_office, yr_square)와 소품(yr_fire, yr_crowd, yr_crowd_gasp)을 엔진 위에 설치 (kk_kitb, sv_kita 필요). 여러 번 실행해도 안전.

    python yr_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "yr_kitb.py"), R)
for s in ("yr_office", "yr_square"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# yr looks B begin", "# yr looks B end", """
try:
    import yr_kitb as _yrb  # noqa: F401  (registers yr_office, yr_square looks)
except Exception as _e:
    print("yr_kitb:", _e)
""")
block(os.path.join(R, "kingdom_props.py"), "# yr crowd begin", "# yr crowd end", """
try:
    import yr_kitb as _yrbp
    BUILDERS.update(_yrbp.BUILDERS)
    SIZES.update(_yrbp.SIZES)
except Exception as _e:
    print("yr_crowd:", _e)
""")
print("yr sets B installed ->", sys.argv[1])
