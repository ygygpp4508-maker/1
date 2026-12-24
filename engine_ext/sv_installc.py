# -*- coding: utf-8 -*-
"""33편 세트C(sv_beach·sv_truck)를 33편 엔진 위에 설치 (gp_kitc, mu_kita 필요). 여러 번 실행해도 안전.

    python sv_installc.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "sv_kitc.py"), R)
for s in ("sv_beach", "sv_truck"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# sv looks C begin", "# sv looks C end", """
try:
    import sv_kitc as _svc  # noqa: F401  (registers sv_beach / sv_truck looks)
except Exception as _e:
    print("sv_kitc:", _e)
""")
print("sv sets C installed ->", sys.argv[1])
