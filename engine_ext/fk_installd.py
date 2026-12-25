# -*- coding: utf-8 -*-
"""36편 세트D(fk_deep)를 34편까지의 엔진 위에 설치 (wl_kita, wl_kitc 필요). 여러 번 실행해도 안전.

    python fk_installd.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "fk_kitd.py"), R)
for e in (".py", ".json"):
    shutil.copy(os.path.join(HERE, "setlib", "fk_deep" + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# fk looks D begin", "# fk looks D end", """
try:
    import fk_kitd as _fkd  # noqa: F401  (registers fk_deep looks)
except Exception as _e:
    print("fk_kitd:", _e)
""")
print("fk set D installed ->", sys.argv[1])
