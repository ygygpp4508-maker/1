# -*- coding: utf-8 -*-
"""17편 "편의점 알바의 밤샘 추리" 확장을 엔진(render_pack/15 위)에 설치. 여러 번 실행해도 안전.

    python cv_install.py <engine_root>

- render/: cv_kit.py(룩 cv_store/cv_store_dim/cv_cold/cv_rain/cv_police/cv_clear + cv_store_police/cv_clear_store, 부품),
  cv_props.py(있으면), setlib/cv_*.py (+ .json)
- sets.py 끝에서 cv_kit import (cv_ 룩 등록), kingdom_props 에 cv_props BUILDERS/SIZES 합침 (있으면)
- 인물: cv_cast.py, 표정: make_faces_cv.py, 효과음: make_sfx_cv.py (각 창에서)
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for f in ("cv_kit.py", "cv_props.py"):
    if os.path.exists(os.path.join(HERE, f)):
        shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("cv_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))
if os.path.exists(os.path.join(HERE, "make_sfx_cv.py")) and "--no-sfx" not in sys.argv:
    subprocess.run([sys.executable, os.path.join(HERE, "make_sfx_cv.py"), eng], check=True)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "sets.py"), "# cv looks", """# cv looks (17편, engine_ext/cv_install.py)
try:
    import cv_kit as _cvk  # noqa: F401  (registers cv_ looks)
except Exception as _e:
    print("cv_kit:", _e)
""")
if os.path.exists(os.path.join(HERE, "cv_props.py")):
    append_once(os.path.join(R, "kingdom_props.py"), "# cv_props", """# cv_props (17편)
try:
    import cv_props as _cvp
    BUILDERS.update(_cvp.BUILDERS)
    SIZES.update(_cvp.SIZES)
except ImportError as _e:
    print("cv_props:", _e)
""")
print("cv installed ->", eng)
