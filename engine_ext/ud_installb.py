# -*- coding: utf-8 -*-
"""30편 세트B(ud_race·ud_sky)를 28·29편 엔진 위에 설치 (gp_kitc, mu_kita 필요). 여러 번 실행해도 안전.

    python ud_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "ud_kitb.py"), R)
for s in ("ud_race", "ud_sky"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# ud looks B begin", "# ud looks B end", """
try:
    import ud_kitb as _udb  # noqa: F401  (registers ud_race / ud_sky looks)
except Exception as _e:
    print("ud_kitb:", _e)
""")
print("ud sets B installed ->", sys.argv[1])
