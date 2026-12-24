# -*- coding: utf-8 -*-
"""34편 세트B(wl_door)를 33편 엔진(sv_kita, gp_kitc) 위에 설치. 여러 번 실행해도 안전.

    python wl_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "wl_kitb.py"), R)
for s in ("wl_door",):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# wl looks B begin", "# wl looks B end", """
try:
    import wl_kitb as _wlb  # noqa: F401  (registers wl_door looks)
except Exception as _e:
    print("wl_kitb:", _e)
""")
print("wl sets B installed ->", sys.argv[1])
