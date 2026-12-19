# -*- coding: utf-8 -*-
"""12편 백화점 세트 설치 (여러 번 실행해도 안전).

    python ds_install.py <engine_root>

- render/: ds_kit.py (부품·룩 ds_day/ds_dark/ds_night), setlib/ds_*.py/json
- sets.py 끝에서 ds_kit import (ds_ 룩 등록)
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
shutil.copy(os.path.join(HERE, "ds_kit.py"), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("ds_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))

p = os.path.join(R, "sets.py")
t = open(p, encoding="utf8").read()
marker = "# ds looks"
if marker in t:
    t = t[:t.index(marker)].rstrip() + "\n"
open(p, "w", encoding="utf8").write(t + """

# ds looks (12편, engine_ext/ds_install.py)
try:
    import ds_kit as _dsk  # noqa: F401  (registers ds_ looks)
except Exception as _e:
    print("ds_kit:", _e)
""")
print("ds installed ->", eng)
