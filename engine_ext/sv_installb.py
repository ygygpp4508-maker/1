# -*- coding: utf-8 -*-
"""33편 세트B(sv_road·sv_bus)를 31편 엔진 위에 설치 (gp_kitb, gp_kitc, kw_kitb, tw_props 필요). 여러 번 실행해도 안전.

    python sv_installb.py <engine_root>

core/propinfo.py 에 앉는 자리 등록 (모두 +y 를 봄):
  sv_bus: seat_l (1.8, 0) 화면 왼쪽, seat_r (-1.8, 0) 화면 오른쪽, 앉는 면 1.5 / back_l (3.3, -4.6), back_r (-3.3, -4.6), 앉는 면 2.0
  sv_road: bench_l (7.1, -0.9), bench_r (4.9, -0.9), 앉는 면 1.4 (noon 룩에만 의자가 있음)
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
for need in ("gp_kitb", "gp_kitc", "kw_kitb", "tw_props"):
    assert os.path.exists(os.path.join(R, need + ".py")), need + ".py 가 없음: 31편 엔진부터 설치하세요"
shutil.copy(os.path.join(HERE, "sv_kitb.py"), R)
for s in ("sv_road", "sv_bus"):
    for e in (".py", ".json"):
        f = os.path.join(HERE, "setlib", s + e)
        if os.path.exists(f):
            shutil.copy(f, os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# sv looks B begin", "# sv looks B end", """
try:
    import sv_kitb as _svb  # noqa: F401  (registers sv_road / sv_bus looks)
except Exception as _e:
    print("sv_kitb:", _e)
""")
block(os.path.join(B, "core", "propinfo.py"), "# sv seats B begin", "# sv seats B end",
      'SEATS["sv_bus"] = {"seat_l": (1.8, 0.0, 0.0, 1.5), "seat_r": (-1.8, 0.0, 0.0, 1.5), "back_l": (3.3, -4.6, 0.0, 2.0), "back_r": (-3.3, -4.6, 0.0, 2.0)}\n'
      'SEATS["sv_road"] = {"bench_l": (7.1, -0.9, 0.0, 1.4), "bench_r": (4.9, -0.9, 0.0, 1.4)}\n'
      'SURFACES["sv_road"] = {"table": (3.4, -1.3, 7.8, 0.9, 2.1)}')
print("sv sets B installed ->", sys.argv[1])
