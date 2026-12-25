# -*- coding: utf-8 -*-
"""35편 세트C(rs_aud·rs_gym·rs_hall)를 35편 엔진 위에 설치 (gp_kitc, mu_kita, pk_kita 필요). 여러 번 실행해도 안전.

    python rs_installc.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "rs_kitc.py"), R)
for s in ("rs_aud", "rs_gym", "rs_hall"):
    for e in (".py", ".json"):
        p = os.path.join(HERE, "setlib", s + e)
        if os.path.exists(p):
            shutil.copy(p, os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# rs looks C begin", "# rs looks C end", """
try:
    import rs_kitc as _rsc  # noqa: F401  (registers rs_aud, rs_gym, rs_hall looks)
except Exception as _e:
    print("rs_kitc:", _e)
""")
print("rs sets C installed ->", sys.argv[1])
