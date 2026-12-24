# -*- coding: utf-8 -*-
"""32편 세트C(mg_gym·mg_gymdoor)를 31편 엔진 위에 설치 (kw_kita, kw_kitb, gp_kitc 필요). 여러 번 실행해도 안전.

    python mg_installc.py <engine_root>

core/propinfo.py 에 등록: SEATS mg_gym edge, edge_l, edge_r (무대 앞 끝에 걸터앉는 자리, 앉는 면 z 1.6).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "mg_kitc.py"), R)
for s in ("mg_gym", "mg_gymdoor"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# mg looks C begin", "# mg looks C end", """
try:
    import mg_kitc as _mgc  # noqa: F401  (registers mg_gym / mg_gymdoor looks)
except Exception as _e:
    print("mg_kitc:", _e)
""")
block(os.path.join(B, "core", "propinfo.py"), "# mg seats C begin", "# mg seats C end",
      'SEATS["mg_gym"] = {"edge": (0.0, -13.7, 0.0, 1.6), "edge_l": (2.6, -13.7, 0.0, 1.6), "edge_r": (-2.6, -13.7, 0.0, 1.6)}')
print("mg sets C installed ->", sys.argv[1])
