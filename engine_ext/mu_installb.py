# -*- coding: utf-8 -*-
"""24편 세트B 를 엔진(render_pack 22+23 위, mu_kitb 가 23편 dr_kitb 를 씀)에 설치. 여러 번 실행해도 안전.

    python mu_installb.py <engine_root>

- render/: mu_kitb.py (룩 mu_jungle_day/night, mu_fall_day, mu_cave_dusk/storm + 부품), setlib/mu_jungle·mu_fall·mu_cave (.py .json)
- sets.py 끝에서 mu_kitb import (룩 등록). 세트A(mu_installa.py)와는 다른 구간을 쓴다.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "mu_kitb.py"), R)
for n in ("mu_jungle", "mu_fall", "mu_cave"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", n + e), os.path.join(R, "setlib"))

BEGIN, END = "# mu setB looks begin", "# mu setB looks end"
path = os.path.join(R, "sets.py")
t = open(path, encoding="utf8").read()
if BEGIN in t:                                        # 자기 구간만 지우고 다시 씀
    t = t[:t.index(BEGIN)].rstrip() + "\n" + t[t.index(END) + len(END):].lstrip("\n")
t = t.rstrip() + """

%s
try:
    import mu_kitb as _mukb  # noqa: F401  (24편, engine_ext/mu_installb.py: registers mu_jungle/mu_fall/mu_cave looks)
except Exception as _e:
    print("mu_kitb:", _e)
%s
""" % (BEGIN, END)
open(path, "w", encoding="utf8").write(t)
print("mu setB installed ->", sys.argv[1])
