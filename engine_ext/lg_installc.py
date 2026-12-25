# -*- coding: utf-8 -*-
"""35편 세트C(lg_train·lg_ward)를 35편 엔진 위에 설치 (gp_kitc, mu_kita, pk_kita, sv_kitb 필요). 여러 번 실행해도 안전.

    python lg_installc.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "lg_kitc.py"), R)
for s in ("lg_train", "lg_ward"):
    for e in (".py", ".json"):
        p = os.path.join(HERE, "setlib", s + e)
        if os.path.exists(p):
            shutil.copy(p, os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# lg looks C begin", "# lg looks C end", """
try:
    import lg_kitc as _lgc  # noqa: F401  (registers lg_train / lg_ward looks)
except Exception as _e:
    print("lg_kitc:", _e)
""")
block(os.path.join(B, "core", "propinfo.py"), "# lg seats C begin", "# lg seats C end", """
SEATS["lg_ward"] = {"bed": (0.0, 0.0, 0.0, 2.0), "chair": (-4.7, 1.8, -25.0, 1.5)}
SURFACES["lg_ward"] = {"side": (2.75, -2.5, 4.45, -1.0, 2.5)}
""")
print("lg sets C installed ->", sys.argv[1])
