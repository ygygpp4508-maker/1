# -*- coding: utf-8 -*-
"""28편 세트A(pk_deck·pk_galley·pk_isle)를 26편 엔진 위에 설치 (mu_kita, mu_kitc 필요). 여러 번 실행해도 안전.

    python pk_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "pk_kita.py"), R)
for s in ("pk_deck", "pk_galley", "pk_isle"):
    for e in (".py", ".json"):
        f = os.path.join(HERE, "setlib", s + e)
        if os.path.exists(f):
            shutil.copy(f, os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# pk looks A begin", "# pk looks A end", """
try:
    import pk_kita as _pka  # noqa: F401  (registers pk_deck / pk_galley / pk_isle looks)
except Exception as _e:
    print("pk_kita:", _e)
""")
print("pk sets A installed ->", sys.argv[1])
