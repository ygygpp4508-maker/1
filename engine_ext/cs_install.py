# -*- coding: utf-8 -*-
"""11편 "매일 밤 지도가 바뀌는 성" 확장을 엔진에 설치 (wz_install.py 다음에 실행, 여러 번 실행해도 안전).

    python cs_install.py <engine_root>

- render/: castle_kit.py(룩·부품), castle_props.py(지도·깃펜·초상화·문·그림자 등), setlib/cs_*.py
- assets/cs_tex/: castle_tex.py 로 그린 지도·초상화·골목 그림
- sets.py 끝에서 castle_kit import (cs_ 룩 등록), kingdom_props 에 castle_props BUILDERS/SIZES 합침
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for f in ("castle_kit.py", "castle_props.py", "overlap_check.py"):
    shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("cs_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))
subprocess.run([sys.executable, os.path.join(HERE, "make_sfx_cs.py"), eng], check=True)
subprocess.run([sys.executable, os.path.join(HERE, "castle_tex.py"), eng, os.path.join(eng, "assets", "cs_tex")], check=True)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "sets.py"), "# cs looks", """# cs looks (11편, engine_ext/cs_install.py)
try:
    import castle_kit as _csk  # noqa: F401  (registers cs_ looks)
except Exception as _e:
    print("castle_kit:", _e)
""")
append_once(os.path.join(R, "kingdom_props.py"), "# castle_props", """# castle_props (11편)
try:
    import castle_props as _cp
    BUILDERS.update(_cp.BUILDERS)
    SIZES.update(_cp.SIZES)
except ImportError as _e:
    print("castle_props:", _e)
""")
print("cs installed ->", eng)

# 11편: pose 에 dur (천천히 이어지는 동작) — plan_story.py
_ps = os.path.join(sys.argv[1] if len(sys.argv) > 1 else "/home/user/eng", "bounce", "tools", "plan_story.py")
_t = open(_ps, encoding="utf8").read()
_a = '            A.pose(a, t, d["pose"], face=d.get("face"))\n'
if _a in _t:
    open(_ps, "w", encoding="utf8").write(_t.replace(_a, '            A.pose(a, t, d["pose"], face=d.get("face"), dur=d.get("dur"))   # dur (s): slow, eased travel (11편)\n'))

# 11편: 함정 구덩이 세트는 이미 진짜 구멍이 있음 → 자동 구멍(돌 조각 고리)이 몸과 겹치지 않게 끈다
_br = os.path.join(sys.argv[1] if len(sys.argv) > 1 else "/home/user/eng", "bounce", "render", "blender_render.py")
_t = open(_br, encoding="utf8").read()
_a = 'for aname in rigs:\n    if any(fr["actors"].get(aname, {}).get("loc", (0, 0, 0))[2] < -0.08 for fr in frames):\n        _make_hole(aname)\n'
if _a in _t:
    open(_br, "w", encoding="utf8").write(_t.replace(_a, 'for aname in rigs:\n    if SET_NAME in ("cs_trap",):   # 11편: set already has a real pit\n        continue\n    if any(fr["actors"].get(aname, {}).get("loc", (0, 0, 0))[2] < -0.08 for fr in frames):\n        _make_hole(aname)\n'))

# 11편: OVERLAP=1 이면 렌더 대신 겹침 검사 (overlap_check.py)
_t = open(_br, encoding="utf8").read()
_a = 'os.makedirs(outdir, exist_ok=True)\nscene.render.filepath'
if _a in _t and "overlap_check.coplanar" not in _t:
    _t = _t.replace('if os.environ.get("OVERLAP"):   # 11편 겹침 검사\n    import overlap_check\n    overlap_check.run(scene, rigs, HELD, HOLES, outdir)\n    raise SystemExit(0)\n', '')
    open(_br, "w", encoding="utf8").write(_t.replace(_a, 'if os.environ.get("OVERLAP"):   # 11편 겹침 검사\n    import overlap_check\n    overlap_check.coplanar(scene, rigs, HELD, outdir) if os.environ.get("OV_COPLANAR") else overlap_check.run(scene, rigs, HELD, HOLES, outdir)\n    raise SystemExit(0)\n' + _a, 1))

# 11편: 숫자 at 이 음수면 장면 시작 전에 미리 자세를 잡아 둔다 (첫 프레임에 기본 자세가 비치지 않게)
_t = open(_ps, encoding="utf8").read()
_a = '    if isinstance(v, (int, float)):\n        return max(0.0, b["_t0"] - T0 + v)\n'
if _a in _t:
    open(_ps, "w", encoding="utf8").write(_t.replace(_a, '    if isinstance(v, (int, float)):\n        if v < 0:   # 11편: pre-roll\n            return b["_t0"] - T0 + v\n        return max(0.0, b["_t0"] - T0 + v)\n'))

# 11편: 점프 웅크림·착지 때 몸이 바닥 밑으로 내려가 발이 바닥에 파묻히지 않게 (겹침 검사)
_bp = os.path.join(sys.argv[1] if len(sys.argv) > 1 else "/home/user/eng", "bounce", "moves", "basic.py")
_t = open(_bp, encoding="utf8").read()
for _a, _b in (("jump_sink=0.55,", "jump_sink=0.18,"), ("land_sink=0.6,", "land_sink=0.18,")):
    _t = _t.replace(_a, _b)
open(_bp, "w", encoding="utf8").write(_t)
_jp = os.path.join(sys.argv[1] if len(sys.argv) > 1 else "/home/user/eng", "bounce", "moves", "jump.py")
_t = open(_jp, encoding="utf8").read()
open(_jp, "w", encoding="utf8").write(_t.replace("    land_sink=0.28,", "    land_sink=0.14,"))
