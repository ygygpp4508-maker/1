# -*- coding: utf-8 -*-
"""25편 세트A(nw_plaza, nw_alley, nw_roof)를 24편 엔진 위에 설치. 여러 번 실행해도 안전.

    python nw_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "nw_kita.py"), R)
for n in ("nw_plaza", "nw_alley", "nw_roof"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", n + e), os.path.join(R, "setlib"))

BEGIN, END = "# nw looks A begin", "# nw looks A end"
path = os.path.join(R, "sets.py")
t = open(path, encoding="utf8").read()
if BEGIN in t:                                        # 자기 구간만 지우고 다시 씀
    t = t[:t.index(BEGIN)].rstrip() + "\n" + t[t.index(END) + len(END):].lstrip("\n")
t = t.rstrip() + """

%s
try:
    import nw_kita as _nwa  # noqa: F401  (25편, engine_ext/nw_installa.py: registers nw set A looks)
except Exception as _e:
    print("nw_kita:", _e)
%s
""" % (BEGIN, END)
open(path, "w", encoding="utf8").write(t)
print("nw set A installed ->", sys.argv[1])
