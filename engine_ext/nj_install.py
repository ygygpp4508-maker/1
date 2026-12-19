# -*- coding: utf-8 -*-
"""13편 "운무곡의 유망주 닌자" 확장을 엔진에 설치 (cs_install.py 다음에 실행, 여러 번 실행해도 안전).

    python nj_install.py <engine_root>

- render/: nj_kit.py(룩·부품), ninja_props.py(바람 매듭·바람개비·은방울·흑무·푸른 학 등), setlib/nj_*.py
- sets.py 끝에서 nj_kit import (nj_ 룩 등록), kingdom_props 에 ninja_props BUILDERS/SIZES 합침
- 인물: ninja_cast.py, 효과음: make_sfx_nj.py
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for f in ("nj_kit.py", "ninja_props.py"):
    shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("nj_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))
if os.path.exists(os.path.join(HERE, "make_sfx_nj.py")) and "--no-sfx" not in sys.argv:
    subprocess.run([sys.executable, os.path.join(HERE, "make_sfx_nj.py"), eng], check=True)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "sets.py"), "# nj looks", """# nj looks (13편, engine_ext/nj_install.py)
try:
    import nj_kit as _njk  # noqa: F401  (registers nj_ looks)
except Exception as _e:
    print("nj_kit:", _e)
""")
append_once(os.path.join(R, "kingdom_props.py"), "# ninja_props", """# ninja_props (13편)
try:
    import ninja_props as _np
    BUILDERS.update(_np.BUILDERS)
    SIZES.update(_np.SIZES)
except ImportError as _e:
    print("ninja_props:", _e)
""")
print("nj installed ->", eng)
