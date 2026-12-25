# -*- coding: utf-8 -*-
"""36편 세트A(fk_hall)를 엔진 위에 설치 (24편 mu_kitc, 28편 pk_kita, 29편 yg_kita 필요). 여러 번 실행해도 안전.

    python fk_installa.py <engine_root>
core/propinfo.py 에 등록: SEATS fk_hall t0~t4 (x 3.2..-3.2, y -0.8), e0 (4.8, 1), e1 (-4.8, 1), 앉는 면 1.2 (룩 +table 용).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "fk_kita.py"), R)
for s in ("fk_hall",):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# fk looks A begin", "# fk looks A end", """
try:
    import fk_kita as _fka  # noqa: F401  (registers fk_hall looks)
except Exception as _e:
    print("fk_kita:", _e)
""")
seats = {"t%d" % i: (3.2 - 1.6 * i, -0.8, 0.0, 1.2) for i in range(5)}                      # 뒤쪽 긴 의자, 화면 왼쪽부터
seats.update(e0=(4.8, 1.0, 90.0, 1.2), e1=(-4.8, 1.0, -90.0, 1.2))                            # 양 끝, 식탁을 봄
block(os.path.join(B, "core", "propinfo.py"), "# fk seats A begin", "# fk seats A end", 'SEATS["fk_hall"] = %r' % seats)
print("fk sets A installed ->", sys.argv[1])
