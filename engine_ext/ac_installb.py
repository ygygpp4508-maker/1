# -*- coding: utf-8 -*-
"""27편 세트B(ac_class·ac_home)를 26편 엔진 위에 설치 (mu_kitc, gp_kitc 필요). 여러 번 실행해도 안전.

    python ac_installb.py <engine_root>

core/propinfo.py 에 앉는 자리 등록 (sit "on", 모두 +y 를 봄):
  ac_class: front_l (2,1.5) 화면 왼쪽, front_r (-2,1.5) 화면 오른쪽, r<줄>_<열> (줄 0 이 앞, 열 0 이 x 6 = 화면 왼쪽). 앉는 면 1.0
  ac_home: sofa_l, sofa_r 앉는 면 1.3 / table_l, table_r 앉는 면 1.0
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "ac_kitb.py"), R)
for s in ("ac_class", "ac_home"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# ac looks B begin", "# ac looks B end", """
try:
    import ac_kitb as _acb  # noqa: F401  (registers ac_class / ac_home looks)
except Exception as _e:
    print("ac_kitb:", _e)
""")
seats = {"front_l": (2.0, 1.5, 0.0, 1.0), "front_r": (-2.0, 1.5, 0.0, 1.0)}
for j, y in enumerate((-1.9, -5.3)):
    for i, x in enumerate((6.0, 2.0, -2.0, -6.0)):
        seats["r%d_%d" % (j, i)] = (x, y, 0.0, 1.0)
home = {"sofa_l": (6.45, -5.7, 0.0, 1.3), "sofa_r": (2.75, -5.7, 0.0, 1.3), "table_l": (-4.05, -5.1, 0.0, 1.0), "table_r": (-7.95, -5.1, 0.0, 1.0)}
block(os.path.join(B, "core", "propinfo.py"), "# ac seats B begin", "# ac seats B end", 'SEATS["ac_class"] = %r\nSEATS["ac_home"] = %r' % (seats, home))
print("ac sets B installed ->", sys.argv[1])
