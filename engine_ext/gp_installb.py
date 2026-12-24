# -*- coding: utf-8 -*-
"""26편 세트B 를 엔진(24편 엔진 위, gp_kitb 가 24편 mu_kitc 를 씀)에 설치. 여러 번 실행해도 안전.

    python gp_installb.py <engine_root>

- render/: gp_kitb.py (룩 gp_corr_night, gp_stair_night, gp_belfry_night + 부품), setlib/gp_corr·gp_stair·gp_belfry (.py .json)
- sets.py 끝에서 gp_kitb import (룩 등록). 세트A(gp_installa.py)와는 다른 구간을 쓴다.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "gp_kitb.py"), R)
for n in ("gp_corr", "gp_stair", "gp_belfry"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", n + e), os.path.join(R, "setlib"))

BEGIN, END = "# gp setB looks begin", "# gp setB looks end"
path = os.path.join(R, "sets.py")
t = open(path, encoding="utf8").read()
if BEGIN in t:                                        # 자기 구간만 지우고 다시 씀
    t = t[:t.index(BEGIN)].rstrip() + "\n" + t[t.index(END) + len(END):].lstrip("\n")
t = t.rstrip() + """

%s
try:
    import gp_kitb as _gpkb  # noqa: F401  (26편, engine_ext/gp_installb.py: registers gp_corr/gp_stair/gp_belfry looks)
except Exception as _e:
    print("gp_kitb:", _e)
%s
""" % (BEGIN, END)
open(path, "w", encoding="utf8").write(t)
print("gp setB installed ->", sys.argv[1])
