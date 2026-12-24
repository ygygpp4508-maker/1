# -*- coding: utf-8 -*-
"""32편 세트C(lv_hall·lv_halldoor)를 31편 엔진 위에 설치 (kw_kita, kw_kitb 필요). 여러 번 실행해도 안전.

    python lv_installc.py <engine_root>

core/propinfo.py 에 등록: SEATS lv_hall throne (0, -12), 앉는 면 z 4.25 (단 높이 2.75 포함).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "lv_kitc.py"), R)
for s in ("lv_hall", "lv_halldoor"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# lv looks C begin", "# lv looks C end", """
try:
    import lv_kitc as _lvc  # noqa: F401  (registers lv_hall / lv_halldoor looks)
except Exception as _e:
    print("lv_kitc:", _e)
""")
block(os.path.join(B, "core", "propinfo.py"), "# lv seats C begin", "# lv seats C end",
      'SEATS["lv_hall"] = {"throne": (0.0, -12.0, 0.0, 4.25)}')
print("lv sets C installed ->", sys.argv[1])
