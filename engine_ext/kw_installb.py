# -*- coding: utf-8 -*-
"""31편 세트B(kw_store·kw_street)를 29편 엔진 위에 설치 (gp_kitc, mu_kita, pk_kita, dr_kitb 필요). 여러 번 실행해도 안전.

    python kw_installb.py <engine_root>

core/propinfo.py 에 등록: SEATS kw_store throne (0, -2.2) 앉는 면 0.8 / SURFACES kw_store counter (계산대 윗면 2.1).
등불은 세트A 의 kw_lamp_part.py 를 쓴다 (없을 때만 같이 든 사본을 깔아 둠).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "kw_kitb.py"), R)
if not os.path.exists(os.path.join(R, "kw_lamp_part.py")):              # 세트A 것이 먼저 깔려 있으면 그대로 둠
    shutil.copy(os.path.join(HERE, "kw_lamp_part.py"), R)
for s in ("kw_store", "kw_street"):
    for e in (".py", ".json"):
        f = os.path.join(HERE, "setlib", s + e)
        if os.path.exists(f):
            shutil.copy(f, os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# kw looks B begin", "# kw looks B end", """
try:
    import kw_kitb as _kwb  # noqa: F401  (registers kw_store / kw_street looks)
except Exception as _e:
    print("kw_kitb:", _e)
""")
block(os.path.join(B, "core", "propinfo.py"), "# kw seats B begin", "# kw seats B end",
      'SEATS["kw_store"] = {"throne": (0.0, -2.2, 0.0, 0.8)}\n'
      'SURFACES["kw_store"] = {"counter": (-3.0, -0.8, 3.0, 0.8, 2.1)}')
print("kw sets B installed ->", sys.argv[1])
