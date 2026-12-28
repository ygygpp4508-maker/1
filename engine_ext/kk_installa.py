# -*- coding: utf-8 -*-
"""38편 세트A(kk_yard, kk_room)를 엔진 위에 설치 (24편 mu_kitc, 28편 pk_kita, 29편 yg_kita, 36편 fk_kita·fk_kitc 필요). 여러 번 실행해도 안전.

    python kk_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "kk_kita.py"), R)
for s in ("kk_yard", "kk_room"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# kk looks A begin", "# kk looks A end", """
try:
    import kk_kita as _kka  # noqa: F401  (registers kk_yard, kk_room looks)
except Exception as _e:
    print("kk_kita:", _e)
""")
print("kk set A installed ->", sys.argv[1])
