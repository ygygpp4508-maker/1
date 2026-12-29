# -*- coding: utf-8 -*-
"""41편 세트A(yr_museum)를 엔진 위에 설치 (36편 fk_kita·fk_kitc, 38편 kk_kita 필요). 여러 번 실행해도 안전.

    python yr_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "yr_kita.py"), R)
for e in (".py", ".json"):
    shutil.copy(os.path.join(HERE, "setlib", "yr_museum" + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# yr looks A begin", "# yr looks A end", """
try:
    import yr_kita as _yra  # noqa: F401  (registers yr_museum looks)
except Exception as _e:
    print("yr_kita:", _e)
""")
print("yr set A installed ->", sys.argv[1])
