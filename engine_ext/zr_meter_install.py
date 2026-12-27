# -*- coding: utf-8 -*-
"""37편 소품(zr_meter.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python zr_meter_install.py <engine_root>

- render/ 에 zr_meter.py 복사 (fk_props, game_props, tw_props, gp_props, yg_props 의 도우미를 씀: 36편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("zr_m_0000") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("zr_meter.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end zr_meter", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end zr_meter"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# zr_meter", """# zr_meter (37편, engine_ext/zr_meter_install.py)
try:
    import zr_meter as _zrm
    BUILDERS.update(_zrm.BUILDERS)
    SIZES.update(_zrm.SIZES)
except ImportError as _e:
    print("zr_meter:", _e)
# end zr_meter
""")
print("zr_meter installed ->", eng)
