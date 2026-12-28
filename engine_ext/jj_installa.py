# -*- coding: utf-8 -*-
"""38편 세트A(jj_hall)를 엔진 위에 설치 (24편 mu_kitc, 28편 pk_kita, 36편 fk_kita 필요). 여러 번 실행해도 안전.

    python jj_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "jj_kita.py"), R)
for e in (".py", ".json"):
    shutil.copy(os.path.join(HERE, "setlib", "jj_hall" + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# jj looks A begin", "# jj looks A end", """
try:
    import jj_kita as _jja  # noqa: F401  (registers jj_hall looks)
except Exception as _e:
    print("jj_kita:", _e)
""")
print("jj set A installed ->", sys.argv[1])
