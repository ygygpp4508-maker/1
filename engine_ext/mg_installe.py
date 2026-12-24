# -*- coding: utf-8 -*-
"""32편 세트E(mg_cafe·mg_lost)를 31편까지 풀린 엔진 위에 설치 (gp_kitc, pk_kita, dr_kitb 필요). 여러 번 실행해도 안전.

    python mg_installe.py <engine_root>

core/propinfo.py 에 등록:
- SEATS["mg_cafe"] (앉는 면 1.0): l<줄><칸> 화면 왼쪽(+x) 식탁 바깥쪽, 가운데를 봄 / r<줄><칸> 화면 오른쪽(-x) 식탁 바깥쪽 /
  li<줄><칸>, ri<줄><칸> 안쪽 긴 의자 (벽 쪽을 봄). 줄 0 이 배식대 쪽 (y -0.4, 6.4, 13.2), 칸 0..2 는 y 순서.
- SURFACES mg_cafe: counter(배식대 윗면 2.4), dish(가운데 빈 접시 2.56) / mg_lost: glass(목도리 위 2.66), shelf(1.45)
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "mg_kite.py"), R)
for s in ("mg_cafe", "mg_lost"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# mg looks E begin", "# mg looks E end", """
try:
    import mg_kite as _mge  # noqa: F401  (registers mg_cafe / mg_lost looks)
except Exception as _e:
    print("mg_kite:", _e)
""")
seats = {}
for n, s in (("l", 1), ("r", -1)):
    for j, y in enumerate((-0.4, 6.4, 13.2)):
        for i in range(3):
            yy = round(y - 2.0 + 2.0 * i, 2)
            seats["%s%d%d" % (n, j, i)] = (s * 11.76, yy, 90.0 * s, 1.0)
            seats["%si%d%d" % (n, j, i)] = (s * 8.04, yy, -90.0 * s, 1.0)
block(os.path.join(B, "core", "propinfo.py"), "# mg seats E begin", "# mg seats E end",
      'SEATS["mg_cafe"] = %r\n' % seats +
      'SURFACES["mg_cafe"] = {"counter": (-8.4, -8.5, 8.4, -6.7, 2.4), "dish": (-1.1, -7.8, 1.1, -7.0, 2.56)}\n'
      'SURFACES["mg_lost"] = {"glass": (-0.9, 0.05, 0.9, 0.75, 2.66), "shelf": (-2.7, -1.1, 2.7, 1.1, 1.45)}')
print("mg sets E installed ->", sys.argv[1])
