# -*- coding: utf-8 -*-
"""43편 세트B(lg_field, lg_forest)와 소품(lg_queue, lg_army)을 엔진 위에 설치 (kk_kita, kk_kitb, sv_kita, gp_kitc 필요). 여러 번 실행해도 안전.

    python lg_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "lg_kitb.py"), R)
for s in ("lg_field", "lg_forest"):
    if not os.path.exists(os.path.join(HERE, "setlib", s + ".py")):
        continue
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# lg looks B begin", "# lg looks B end", """
try:
    import lg_kitb as _lgb  # noqa: F401  (registers lg_field, lg_forest looks)
except Exception as _e:
    print("lg_kitb:", _e)
""")
block(os.path.join(R, "kingdom_props.py"), "# lg crowd begin", "# lg crowd end", """
try:
    import lg_kitb as _lgbp
    BUILDERS.update(_lgbp.BUILDERS)
    SIZES.update(_lgbp.SIZES)
except Exception as _e:
    print("lg_crowd:", _e)
""")
print("lg sets B installed ->", sys.argv[1])
