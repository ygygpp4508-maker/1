# -*- coding: utf-8 -*-
"""35편 세트B(rs_class, rs_cafe)를 33편 이후 엔진(sv_kita, gp_kitc) 위에 설치. 여러 번 실행해도 안전.

    python rs_installb.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "rs_kitb.py"), R)
for s in ("rs_class", "rs_cafe"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# rs looks B begin", "# rs looks B end", """
try:
    import rs_kitb as _rsb  # noqa: F401  (registers rs_class, rs_cafe looks)
except Exception as _e:
    print("rs_kitb:", _e)
""")
block(os.path.join(B, "core", "propinfo.py"), "# rs seats B begin", "# rs seats B end", """
SEATS["rs_class"] = {"s0": (5.0, -3.6, 50.0, 1.0), "s1": (5.5, 0.8, 50.0, 1.0), "s2": (6.0, 5.2, 50.0, 1.0), "s3": (-5.0, -3.6, -50.0, 1.0), "s4": (-5.5, 0.8, -50.0, 1.0), "s5": (-6.0, 5.2, -50.0, 1.0)}
SEATS["rs_cafe"] = {"t%d" % (i + 4 * j): (x, y, 0.0, 1.0) for j, y in enumerate((-0.6, -5.6)) for i, x in enumerate((5.55, 1.85, -1.85, -5.55))}
""")
print("rs sets B installed ->", sys.argv[1])
