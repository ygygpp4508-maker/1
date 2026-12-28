# -*- coding: utf-8 -*-
"""39편 소품(sd_fx.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python sd_fx_install.py <engine_root>

- render/ 에 sd_fx.py 복사 (29편 yg_props.py 까지 깔린 엔진)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("zr_cat") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("sd_fx.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end sd_fx", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end sd_fx"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# sd_fx", """# sd_fx (39편, engine_ext/sd_fx_install.py)
try:
    import sd_fx as _sdf
    BUILDERS.update(_sdf.BUILDERS)
    SIZES.update(_sdf.SIZES)
except ImportError as _e:
    print("sd_fx:", _e)
# end sd_fx
""")
print("sd_fx installed ->", eng)
