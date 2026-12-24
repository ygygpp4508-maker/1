# -*- coding: utf-8 -*-
"""26편 세트A(gp_steps·gp_class)를 24편 엔진 위에 설치 (mu_kitc, mu_kita, dr_kita, dr_kitb 필요). 여러 번 실행해도 안전.

    python gp_installa.py <engine_root>

core/propinfo.py 에 의자 자리 SEATS["gp_class"] 등록 (sit "on"): front_l (2,1.5) 화면 왼쪽, front_r (-2,1.5) 화면 오른쪽,
r<줄>_<열> 뒤쪽 의자 (줄 0 이 앞, 열 0 이 x 6 = 화면 왼쪽). 모두 yaw 0, 앉는 면 1.0.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "gp_kita.py"), R)
for s in ("gp_steps", "gp_class"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# gp looks A begin", "# gp looks A end", """
try:
    import gp_kita as _gpa  # noqa: F401  (registers gp_steps / gp_class looks)
except Exception as _e:
    print("gp_kita:", _e)
""")
seats = {"front_l": (2.0, 1.5, 0.0, 1.0), "front_r": (-2.0, 1.5, 0.0, 1.0)}
for j, y in enumerate((-1.9, -5.3, -8.7, -12.1)):
    for i, x in enumerate((6.0, 2.0, -2.0, -6.0)):
        seats["r%d_%d" % (j, i)] = (x, y, 0.0, 1.0)
block(os.path.join(B, "core", "propinfo.py"), "# gp seats A begin", "# gp seats A end", 'SEATS["gp_class"] = %r' % seats)
print("gp sets A installed ->", sys.argv[1])
