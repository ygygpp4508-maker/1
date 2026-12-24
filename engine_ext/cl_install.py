# -*- coding: utf-8 -*-
"""22편 세트 확장을 엔진(render_pack/20 위, hp_·tw_ 포함)에 설치. 여러 번 실행해도 안전.

    python cl_install.py <engine_root>

- render/: cl_kit.py (룩 cl_street_day/night/stars/dawn, cl_hall_day, cl_cave, cl_toilet + 부품), setlib/cl_*.py (+ .json)
- sets.py 끝에서 cl_kit import (cl_ 룩 등록)
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "cl_kit.py"), R)
for f in sorted(os.listdir(os.path.join(HERE, "setlib"))):
    if f.startswith("cl_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))

BEGIN, END = "# cl looks begin", "# cl looks end"
path = os.path.join(R, "sets.py")
t = open(path, encoding="utf8").read()
if BEGIN in t:                                        # 자기 구간만 지우고 다시 씀 (다른 편·다른 창이 붙인 코드는 그대로)
    t = t[:t.index(BEGIN)].rstrip() + "\n" + t[t.index(END) + len(END):].lstrip("\n")
t = t.rstrip() + """

%s (22편, engine_ext/cl_install.py)
try:
    import cl_kit as _clk  # noqa: F401  (registers cl_ looks)
except Exception as _e:
    print("cl_kit:", _e)
%s
""" % (BEGIN, END)
open(path, "w", encoding="utf8").write(t)
print("cl sets installed ->", sys.argv[1])
