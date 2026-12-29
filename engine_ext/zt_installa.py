# -*- coding: utf-8 -*-
"""42편 세트A(zt_hall, zt_room)를 엔진 위에 설치 (29편 yg_kita, 36편 fk_kita·fk_kitc, 38편 kk_kita 필요). 여러 번 실행해도 안전.

    python zt_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "zt_kita.py"), R)
for n in ("zt_hall", "zt_room"):
    for e in (".py", ".json"):
        if os.path.exists(os.path.join(HERE, "setlib", n + e)):
            shutil.copy(os.path.join(HERE, "setlib", n + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# zt looks A begin", "# zt looks A end", """
try:
    import zt_kita as _zta  # noqa: F401  (registers zt looks)
except Exception as _e:
    print("zt_kita:", _e)
""")
print("zt set A installed ->", sys.argv[1])
