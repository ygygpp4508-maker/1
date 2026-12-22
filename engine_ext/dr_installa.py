# -*- coding: utf-8 -*-
"""23편 세트A(dr_home·dr_bath·dr_ice·dr_desert)를 22편 엔진 위에 설치. 여러 번 실행해도 안전.

    python dr_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "dr_kita.py"), R)
for s in ("dr_home", "dr_bath", "dr_ice", "dr_desert"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))

BEGIN, END = "# dr looks A begin", "# dr looks A end"
path = os.path.join(R, "sets.py")
t = open(path, encoding="utf8").read()
if BEGIN in t:                                        # 자기 구간만 지우고 다시 씀
    t = t[:t.index(BEGIN)].rstrip() + "\n" + t[t.index(END) + len(END):].lstrip("\n")
t = t.rstrip() + """

%s (23편, engine_ext/dr_installa.py)
try:
    import dr_kita as _dra  # noqa: F401  (registers dr_ looks: home bath ice desert)
except Exception as _e:
    print("dr_kita:", _e)
%s
""" % (BEGIN, END)
open(path, "w", encoding="utf8").write(t)
print("dr sets A installed ->", sys.argv[1])
