# -*- coding: utf-8 -*-
"""25편 세트B(nw_room·nw_lunch·nw_club·nw_top·nw_press)를 24편 엔진 위에 설치 (mu_kitc 필요). 여러 번 실행해도 안전.

    python nw_installb.py <engine_root>

core/propinfo.py 에 앉기 자리 등록 (sit "on"): nw_room bed / nw_lunch l0 l1 r0 r1 / nw_press pile pile_l pile_r.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "nw_kitb.py"), R)
for s in ("nw_room", "nw_lunch", "nw_club", "nw_top", "nw_press"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# nw looks B begin", "# nw looks B end", """
try:
    import nw_kitb as _nwb  # noqa: F401  (registers nw_room / nw_lunch / nw_club / nw_top / nw_press looks)
except Exception as _e:
    print("nw_kitb:", _e)
""")
seats = {
    "nw_room": {"bed": (0.0, 0.0, 0.0, 1.4)},
    "nw_lunch": {"l0": (5.2, 2.0, -90.0, 1.4), "l1": (5.2, 6.2, -90.0, 1.4), "r0": (-5.2, 2.0, 90.0, 1.4), "r1": (-5.2, 6.2, 90.0, 1.4)},
    "nw_press": {"pile": (0.0, 2.0, 0.0, 1.0), "pile_l": (1.5, 2.0, 0.0, 1.0), "pile_r": (-1.5, 2.0, 0.0, 1.0)},
}
block(os.path.join(B, "core", "propinfo.py"), "# nw seats B begin", "# nw seats B end", "\n".join("SEATS[%r] = %r" % kv for kv in seats.items()))
print("nw sets B installed ->", sys.argv[1])
