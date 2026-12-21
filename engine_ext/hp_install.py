# -*- coding: utf-8 -*-
"""20편 "성적이 체력인 학교" 세트 확장을 엔진(render_pack/19 위, tw_ 포함)에 설치. 여러 번 실행해도 안전.

    python hp_install.py <engine_root>

- render/: hp_kit.py (룩 hp_class/hp_class_noon/hp_basement/hp_hall/hp_hall_dark/hp_hall_bright/hp_field, 부품),
  setlib/hp_*.py (+ .json)
- sets.py 끝에서 hp_kit import (hp_ 룩 등록)
- core/propinfo.py 에 의자 자리 SEATS 등록 (sit "on"): hp_classroom "c<열>_<행>", hp_hall "h<열>_<행>" = (x, y, yaw, 앉는 높이 1.55)
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
shutil.copy(os.path.join(HERE, "hp_kit.py"), R)
for f in os.listdir(os.path.join(HERE, "setlib")):
    if f.startswith("hp_"):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        t = t[:t.index(marker)].rstrip() + "\n"
    open(path, "w", encoding="utf8").write(t + "\n\n" + code)


append_once(os.path.join(R, "sets.py"), "# hp looks", """# hp looks (20편, engine_ext/hp_install.py)
try:
    import hp_kit as _hpk  # noqa: F401  (registers hp_ looks)
except Exception as _e:
    print("hp_kit:", _e)
""")
CL_X, CL_Y = (-6.0, -2.0, 2.0, 6.0), (-5.0, -1.0, 3.0, 7.0)
HL_X, HL_Y = (-9.0, -3.0, 3.0, 9.0), (-8.0, -3.0, 2.0, 7.0, 12.0)
cl = {"c%d_%d" % (i, j): (x, round(y + 1.4, 2), 180.0, 1.55) for i, x in enumerate(CL_X) for j, y in enumerate(CL_Y)}
hl = {"h%d_%d" % (i, j): (x, round(y + 1.4, 2), 180.0, 1.55) for i, x in enumerate(HL_X) for j, y in enumerate(HL_Y)}
append_once(os.path.join(eng, "bounce", "core", "propinfo.py"), "# hp seats", "# hp seats (20편)\n"
            "SEATS[\"hp_classroom\"] = %r\nSEATS[\"hp_hall\"] = %r\n" % (cl, hl))
print("hp installed ->", eng)
