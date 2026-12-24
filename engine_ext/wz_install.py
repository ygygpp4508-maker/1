# -*- coding: utf-8 -*-
"""10편 "F급 쓰레기 지팡이가 태초의 지팡이였다" 확장을 엔진에 설치 (ng_install.py 다음에 실행, 여러 번 실행해도 안전).

    python wz_install.py <engine_root>

- render/: wz_kit.py(마을 부품·룩), wizard_props.py(지팡이·수정 구슬 등), wizard_boss.py(보스 노크투른), setlib/wz_*.py
- sets.py 끝에서 wz_kit import (wz_ 룩 등록), kingdom_props 에 wizard_props BUILDERS/SIZES 합침,
  creatures.build 에 "nocturn[:pose]" 추가
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for f in ("wz_kit.py", "wizard_props.py", "wizard_boss.py"):
    shutil.copy(os.path.join(HERE, f), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("wz_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "sets.py"), "# wz looks", """# wz looks (10편, engine_ext/wz_install.py)
try:
    import wz_kit as _wzk  # noqa: F401  (registers wz_ looks)
except Exception as _e:
    print("wz_kit:", _e)
""")
append_once(os.path.join(R, "kingdom_props.py"), "# wizard_props", """# wizard_props (10편)
try:
    import wizard_props as _wp
    BUILDERS.update(_wp.BUILDERS)
    SIZES.update(_wp.SIZES)
except ImportError as _e:
    print("wizard_props:", _e)
""")
C = os.path.join(R, "creatures.py")
t = open(C, encoding="utf8").read()
if "wz_nocturn" not in t:
    old = '''    else:
        raise ValueError("unknown creature style %r" % style_spec)'''
    assert old in t
    t = t.replace(old, '''    elif style == "nocturn":                         # wz_nocturn: 10편 보스 (wizard_boss.py)
        import wizard_boss
        wizard_boss.nocturn(k, pose=arg or "float")
''' + old, 1)
    open(C, "w", encoding="utf8").write(t)
t = open(C, encoding="utf8").read()
if '"golem", "nocturn")' not in t:
    t = t.replace('"gatekeeper", "golem")', '"gatekeeper", "golem", "nocturn")', 1)
    open(C, "w", encoding="utf8").write(t)
print("wz installed ->", eng)
