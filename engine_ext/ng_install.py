# -*- coding: utf-8 -*-
"""9편 "대답하면 안 되는 밤" 확장을 엔진에 설치 (school_install.py 다음에 실행, 여러 번 실행해도 안전).

    python ng_install.py <engine_root>

- render/: sj_kit.py(4편 한옥·돌담), ng_kit.py(안개·종루·우물·창호지·대나무), ng_props.py, setlib/ng_*.py
- sets.py 끝에서 ng_kit 를 import 해서 ng_ 룩 등록
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for f in ("sj_kit.py", "ng_kit.py", "ng_props.py"):
    if os.path.exists(os.path.join(HERE, f)):
        shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("ng_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "sets.py"), "# ng looks", """# ng looks (9편, engine_ext/ng_install.py)
try:
    import ng_kit as _ngk  # noqa: F401  (registers ng_ looks)
except Exception as _e:
    print("ng_kit:", _e)
""")
append_once(os.path.join(R, "kingdom_props.py"), "# ng_props", """# ng_props (9편)
try:
    import ng_props as _np
    BUILDERS.update(_np.BUILDERS)
    SIZES.update(_np.SIZES)
except ImportError as _e:
    print("ng_props:", _e)
""")
SP = os.path.join(R, "sets.py")
t = open(SP, encoding="utf8").read()
if "ng_nostars" not in t:
    t = t.replace('    if kind == "night":\n        col = ramp(z, [(0.0, "#0f2029")',
                  '    if kind == "night" and not lk.get("no_stars"):  # ng_nostars\n        col = ramp(z, [(0.0, "#0f2029")', 1)
    assert "ng_nostars" in t
    open(SP, "w", encoding="utf8").write(t)
print("ng installed ->", eng)

# 9편: 높은 마루/방바닥 위에 서기 — beat "elev": {"sy": 1.0} = root.z 를 그만큼 올림 (흔들림 없음)
PS = os.path.join(eng, "bounce", "tools", "plan_story.py")
t = open(PS, encoding="utf8").read()
if "ng_elev" not in t:
    anchor = '    for name, L in (b.get("talls") or {}).items():'
    assert anchor in t
    t = t.replace(anchor, '''    for name, h in (b.get("elev") or {}).items():      # ng_elev (9편): stand on a raised floor
        if name in actors:
            def _ev(actor, t, _h=float(h)):
                return {"root.z": _h}
            actors[name].layer(_ev)
''' + anchor, 1)
    open(PS, "w", encoding="utf8").write(t)
    print("plan_story: ng_elev")

# 9편: 공포용 차가운 색보정 프리셋 (grade.py --grade ng_cold)
GP = os.path.join(eng, "bounce", "tools", "grade.py")
t = open(GP, encoding="utf8").read()
if "ng_cold" not in t:
    t = t.replace("PRESETS = {\n", 'PRESETS = {\n    "ng_cold": dict(clarity=0.3, clarity_sigma=0.022, contrast=0.28, black=0.015, gamma=0.96, vibrance=0.12,\n                    sat=0.9, warm=-0.02, shadow_cool=0.05, green_damp=0.3, green_warm=0.0),  # ng_cold\n', 1)
    open(GP, "w", encoding="utf8").write(t)
    print("grade: ng_cold")
