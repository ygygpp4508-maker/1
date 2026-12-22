# -*- coding: utf-8 -*-
"""24편 세트A(mu_beach)를 23편 엔진 위에 설치. 여러 번 실행해도 안전.

    python mu_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "mu_kita.py"), R)
for e in (".py", ".json"):
    shutil.copy(os.path.join(HERE, "setlib", "mu_beach" + e), os.path.join(R, "setlib"))

BEGIN, END = "# mu looks A begin", "# mu looks A end"
path = os.path.join(R, "sets.py")
t = open(path, encoding="utf8").read()
if BEGIN in t:                                        # 자기 구간만 지우고 다시 씀
    t = t[:t.index(BEGIN)].rstrip() + "\n" + t[t.index(END) + len(END):].lstrip("\n")
t = t.rstrip() + """

%s
try:
    import mu_kita as _mua  # noqa: F401  (24편, engine_ext/mu_installa.py: registers mu_beach looks)
except Exception as _e:
    print("mu_kita:", _e)
%s
""" % (BEGIN, END)
open(path, "w", encoding="utf8").write(t)
print("mu set A installed ->", sys.argv[1])
