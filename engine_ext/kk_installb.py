# -*- coding: utf-8 -*-
"""38편 세트B(kk_arena·kk_road·kk_cliff)와 소품 kk_crowd 를 엔진 위에 설치 (fk_kita, fk_kitc, yg_kita 필요). 여러 번 실행해도 안전.

    python kk_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "kk_kitb.py"), R)
for s in ("kk_arena", "kk_road", "kk_cliff"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# kk looks B begin", "# kk looks B end", """
try:
    import kk_kitb as _kkb  # noqa: F401  (registers kk_arena / kk_road / kk_cliff looks)
except Exception as _e:
    print("kk_kitb:", _e)
""")
block(os.path.join(R, "kingdom_props.py"), "# kk crowd begin", "# kk crowd end", """
try:
    import kk_kitb as _kkbp
    BUILDERS.update(_kkbp.BUILDERS)
    SIZES.update(_kkbp.SIZES)
except Exception as _e:
    print("kk_crowd:", _e)
""")
print("kk sets B installed ->", sys.argv[1])
