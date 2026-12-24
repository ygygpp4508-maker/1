# -*- coding: utf-8 -*-
"""32편 세트D(lv_ice·lv_castle)를 31편까지 풀린 엔진 위에 설치 (31편 kw_kita 필요). 여러 번 실행해도 안전.

    python lv_installd.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "lv_kitd.py"), R)
for s in ("lv_ice", "lv_castle"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# lv looks D begin", "# lv looks D end", """
try:
    import lv_kitd as _lvd  # noqa: F401  (registers lv_ice / lv_castle looks)
except Exception as _e:
    print("lv_kitd:", _e)
""")
print("lv sets D installed ->", sys.argv[1])
