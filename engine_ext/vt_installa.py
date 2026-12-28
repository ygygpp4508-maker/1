# -*- coding: utf-8 -*-
"""40편 세트A(vt_vault)와 큰 문 소품(vt_door*)을 엔진 위에 설치 (36편 fk_kita, 38편 kk_kita 필요). 여러 번 실행해도 안전.

    python vt_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
for f in ("vt_kita.py", "vt_doors.py"):
    shutil.copy(os.path.join(HERE, f), R)
for e in (".py", ".json"):
    shutil.copy(os.path.join(HERE, "setlib", "vt_vault" + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# vt looks A begin", "# vt looks A end", """
try:
    import vt_kita as _vta  # noqa: F401  (registers vt_vault looks)
except Exception as _e:
    print("vt_kita:", _e)
""")
block(os.path.join(R, "kingdom_props.py"), "# vt doors begin", "# vt doors end", """
try:
    import vt_doors as _vtd
    BUILDERS.update(_vtd.BUILDERS)
    SIZES.update(_vtd.SIZES)
except ImportError as _e:
    print("vt_doors:", _e)
""")
print("vt set A installed ->", sys.argv[1])
