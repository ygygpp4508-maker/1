# -*- coding: utf-8 -*-
"""29편 세트B(yg_field·yg_home)를 28편 엔진 위에 설치 (gp_kitc, mu_kita, pk_kita 필요). 여러 번 실행해도 안전.

    python yg_installb.py <engine_root>

core/propinfo.py 에 앉는 자리 등록 (식탁 뒤에 나란히 카메라를 봄):
  yg_home: sodam (1.6, 2.45) 화면 왼쪽, 방석 윗면 1.05 / mujin (-1.6, 2.45) 화면 오른쪽, 앉는 면 0.7
  소담 키 0.64, 무진 키 0.90 (plan 의 talls) 일 때 허벅지가 식탁 밑(1.8)에 들어감. 두 자리를 바꾸면 무진 다리가 식탁을 뚫음.
소품을 올리는 면: "on": "table" (식탁 윗면 2.0)
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "yg_kitb.py"), R)
for s in ("yg_field", "yg_home"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# yg looks B begin", "# yg looks B end", """
try:
    import yg_kitb as _ygb  # noqa: F401  (registers yg_field / yg_home looks)
except Exception as _e:
    print("yg_kitb:", _e)
""")
block(os.path.join(B, "core", "propinfo.py"), "# yg seats B begin", "# yg seats B end",
      'SEATS["yg_home"] = {"sodam": (1.6, 2.45, 0.0, 1.05), "mujin": (-1.6, 2.45, 0.0, 0.7)}\n'
      'SURFACES["yg_home"] = {"table": (-2.5, 3.5, 2.5, 6.5, 2.0)}')
print("yg sets B installed ->", sys.argv[1])
