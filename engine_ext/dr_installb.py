# -*- coding: utf-8 -*-
"""23편 세트B 를 엔진(render_pack/22 위)에 설치. 여러 번 실행해도 안전.

    python dr_installb.py <engine_root>

- render/: dr_kitb.py (룩 dr_hub_day/dusk/night, dr_sea_day/sunset, dr_cloud_day + 부품), setlib/dr_hub·dr_sea·dr_cloud (.py .json)
- sets.py 끝에서 dr_kitb import (룩 등록). 세트A(dr_installa.py)와는 다른 구간을 쓴다.
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(sys.argv[1], "bounce", "render")
shutil.copy(os.path.join(HERE, "dr_kitb.py"), R)
for n in ("dr_hub", "dr_sea", "dr_cloud"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", n + e), os.path.join(R, "setlib"))

BEGIN, END = "# dr setB looks begin", "# dr setB looks end"
path = os.path.join(R, "sets.py")
t = open(path, encoding="utf8").read()
if BEGIN in t:                                        # 자기 구간만 지우고 다시 씀
    t = t[:t.index(BEGIN)].rstrip() + "\n" + t[t.index(END) + len(END):].lstrip("\n")
t = t.rstrip() + """

%s
try:
    import dr_kitb as _drkb  # noqa: F401  (23편, engine_ext/dr_installb.py: registers dr_hub/dr_sea/dr_cloud looks)
except Exception as _e:
    print("dr_kitb:", _e)
%s
""" % (BEGIN, END)
open(path, "w", encoding="utf8").write(t)
print("dr setB installed ->", sys.argv[1])
