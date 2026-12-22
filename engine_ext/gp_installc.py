# -*- coding: utf-8 -*-
"""26편 세트C(gp_room·gp_snow·gp_gym + 소품 gp_snowfall)를 24편 엔진 위에 설치 (mu_kitc 필요). 여러 번 실행해도 안전.

    python gp_installc.py <engine_root>

core/propinfo.py 에 앉는 자리 SEATS["gp_room"] 등록: desk (0,1.3) 앉는 면 1.0 / bed (5.5,-1.5) 침대 발치, 앉는 면 1.95. 둘 다 +y 를 봄.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
for f in ("gp_kitc.py", "gp_snowfall.py"):
    shutil.copy(os.path.join(HERE, f), R)
for s in ("gp_room", "gp_snow", "gp_gym"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# gp looks C begin", "# gp looks C end", """
try:
    import gp_kitc as _gpc  # noqa: F401  (registers gp_room / gp_snow / gp_gym looks)
except Exception as _e:
    print("gp_kitc:", _e)
""")
block(os.path.join(R, "kingdom_props.py"), "# gp_snowfall begin", "# gp_snowfall end", """
try:
    import gp_snowfall as _gps
    BUILDERS.update(_gps.BUILDERS)
    SIZES.update(_gps.SIZES)
except ImportError as _e:
    print("gp_snowfall:", _e)
""")
block(os.path.join(B, "core", "propinfo.py"), "# gp seats C begin", "# gp seats C end",
      'SEATS["gp_room"] = %r' % {"desk": (0.0, 1.3, 0.0, 1.0), "bed": (5.5, -1.5, 0.0, 1.95)})
print("gp sets C installed ->", sys.argv[1])
