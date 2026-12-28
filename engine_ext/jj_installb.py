# -*- coding: utf-8 -*-
"""38편 세트B(jj_field·jj_office·jj_trick)를 엔진 위에 설치 (36편 엔진의 fk_kita, fk_kitc, yg_kita 필요). 여러 번 실행해도 안전.

    python jj_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "jj_kitb.py"), R)
for s in ("jj_field", "jj_office", "jj_trick"):
    for e in (".py", ".json"):
        f = os.path.join(HERE, "setlib", s + e)
        if os.path.exists(f):
            shutil.copy(f, os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# jj looks B begin", "# jj looks B end", """
try:
    import jj_kitb as _jjb  # noqa: F401  (registers jj_field / jj_office / jj_trick looks)
except Exception as _e:
    print("jj_kitb:", _e)
""")
print("jj sets B installed ->", sys.argv[1])
