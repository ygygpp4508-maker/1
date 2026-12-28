# -*- coding: utf-8 -*-
"""39편 세트B(sd_field, sd_village)와 병사 줄 소품 셋을 엔진 위에 설치 (kk_kitb, sv_kita 필요). 여러 번 실행해도 안전.

    python sd_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "sd_kitb.py"), R)
for s in ("sd_field", "sd_village"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# sd looks B begin", "# sd looks B end", """
try:
    import sd_kitb as _sdb  # noqa: F401  (registers sd_field, sd_village looks)
except Exception as _e:
    print("sd_kitb:", _e)
""")
block(os.path.join(R, "kingdom_props.py"), "# sd troops begin", "# sd troops end", """
try:
    import sd_kitb as _sdbp
    BUILDERS.update(_sdbp.BUILDERS)
    SIZES.update(_sdbp.SIZES)
except Exception as _e:
    print("sd_troops:", _e)
""")
print("sd sets B installed ->", sys.argv[1])
