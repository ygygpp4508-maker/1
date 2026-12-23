# -*- coding: utf-8 -*-
"""31편 세트A(kw_tomb·kw_past)와 등불(kw_lamp_part)을 29편 엔진 위에 설치 (28편 pk_kita 필요). 여러 번 실행해도 안전.

    python kw_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
for f in ("kw_lamp_part.py", "kw_kita.py"):
    shutil.copy(os.path.join(HERE, f), R)
for s in ("kw_tomb", "kw_past"):
    for e in (".py", ".json"):
        f = os.path.join(HERE, "setlib", s + e)
        if os.path.exists(f):
            shutil.copy(f, os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# kw looks A begin", "# kw looks A end", """
try:
    import kw_kita as _kwa  # noqa: F401  (registers kw_tomb / kw_past looks)
except Exception as _e:
    print("kw_kita:", _e)
""")
print("kw sets A installed ->", sys.argv[1])
