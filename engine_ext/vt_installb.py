# -*- coding: utf-8 -*-
"""40편 세트B(vt_alley·vt_roof)와 도둑 무리·나무문 소품을 엔진 위에 설치 (fk_kita, fk_kitc, yg_kita 필요). 여러 번 실행해도 안전.

    python vt_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "vt_kitb.py"), R)
for s in ("vt_alley", "vt_roof"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# vt looks B begin", "# vt looks B end", """
try:
    import vt_kitb as _vtb  # noqa: F401  (registers vt_alley / vt_roof looks)
except Exception as _e:
    print("vt_kitb:", _e)
""")
block(os.path.join(R, "kingdom_props.py"), "# vt crowd begin", "# vt crowd end", """
try:
    import vt_kitb as _vtbp
    BUILDERS.update(_vtbp.BUILDERS)
    SIZES.update(_vtbp.SIZES)
except Exception as _e:
    print("vt_props_b:", _e)
""")
print("vt sets B installed ->", sys.argv[1])
