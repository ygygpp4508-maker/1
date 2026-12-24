# -*- coding: utf-8 -*-
"""24편 세트C(mu_deck·mu_hall·mu_alley·mu_class)를 23편 엔진 위에 설치 (dr_kita, dr_kitb, cl_kit 필요). 여러 번 실행해도 안전.

    python mu_installc.py <engine_root>

core/propinfo.py 에 의자 자리 SEATS["mu_class"] 등록 (sit "on"): front_l (1.7,1.5) 화면 왼쪽, front_r (-1.7,1.5) 화면 오른쪽,
r<줄>_<열> 뒤쪽 의자 (줄 0 이 앞, 열 0 이 x -6.3). 모두 yaw 0 (+y 를 봄), 앉는 면 1.0.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "mu_kitc.py"), R)
for s in ("mu_deck", "mu_hall", "mu_alley", "mu_class"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# mu looks C begin", "# mu looks C end", """
try:
    import mu_kitc as _muc  # noqa: F401  (registers mu_deck / mu_hall / mu_alley / mu_class looks)
except Exception as _e:
    print("mu_kitc:", _e)
""")
seats = {"front_l": (2.25, 1.5, 0.0, 1.0), "front_r": (-2.25, 1.5, 0.0, 1.0)}
for j, y in enumerate((-3.4, -7.2)):
    for i, x in enumerate((-6.3, -2.1, 2.1, 6.3)):
        seats["r%d_%d" % (j, i)] = (x, y, 0.0, 1.0)
block(os.path.join(B, "core", "propinfo.py"), "# mu seats C begin", "# mu seats C end", 'SEATS["mu_class"] = %r' % seats)
print("mu sets C installed ->", sys.argv[1])
