# -*- coding: utf-8 -*-
"""14편 "지구행 마지막 우주선" 확장을 엔진에 설치 (cs_install.py 다음에 실행, 여러 번 실행해도 안전).

    python sp_install.py <engine_root>

- render/: sp_kit.py(룩 sp_day/sp_dark/sp_space/sp_earth·부품), space_props.py(있으면), setlib/sp_*.py (+ .json)
- sets.py 끝에서 sp_kit import (sp_ 룩 등록), kingdom_props 에 space_props BUILDERS/SIZES 합침
- 인물: space_cast.py, 효과음: make_sfx_sp.py
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for f in ("sp_kit.py", "space_props.py"):
    if os.path.exists(os.path.join(HERE, f)):
        shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("sp_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))
if os.path.exists(os.path.join(HERE, "make_sfx_sp.py")) and "--no-sfx" not in sys.argv:
    subprocess.run([sys.executable, os.path.join(HERE, "make_sfx_sp.py"), eng], check=True)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "sets.py"), "# sp looks", """# sp looks (14편, engine_ext/sp_install.py)
try:
    import sp_kit as _spk  # noqa: F401  (registers sp_ looks)
except Exception as _e:
    print("sp_kit:", _e)
""")
append_once(os.path.join(R, "kingdom_props.py"), "# space_props", """# space_props (14편)
try:
    import space_props as _sp
    BUILDERS.update(_sp.BUILDERS)
    SIZES.update(_sp.SIZES)
except ImportError as _e:
    print("space_props:", _e)
""")
print("sp installed ->", eng)
append_once(os.path.join(eng, "bounce", "core", "propinfo.py"), "# sp seats", """# sp seats (14편: 셔틀 조종석)
SEATS["sp_cockpit"] = {"pilot": (0.0, 0.3, 180.0, 2.0)}
""")
append_once(os.path.join(eng, "bounce", "moves", "fall.py"), "# no floor fx", """# no floor fx (14편, 코르소: 누울 때 바닥에 생기는 터짐·먼지 효과가 어색함 -> 모든 넘어짐/눕기에서 없앰)
def _impact(scene, a, t, along, beside=2.2, n=4, burst=1.6):
    return
""")
# no floor fx 2: 무릎 꿇기·눕기·숙이기로 몸이 바닥 아래로 내려갈 때 생기던 구멍+바닥 조각(pit/chunk)도 끔
_br = os.path.join(eng, "bounce", "render", "blender_render.py")
_s = open(_br).read()
if "if False and any(fr[\"actors\"]" not in _s:
    _s = _s.replace('    if any(fr["actors"].get(aname, {}).get("loc", (0, 0, 0))[2] < -0.08 for fr in frames):\n        _make_hole(aname)',
                    '    if False and any(fr["actors"].get(aname, {}).get("loc", (0, 0, 0))[2] < -0.08 for fr in frames):  # no floor fx\n        _make_hole(aname)')
    open(_br, "w").write(_s)
