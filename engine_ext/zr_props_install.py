# -*- coding: utf-8 -*-
"""37편 소품(zr_props.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python zr_props_install.py <engine_root>

- render/ 에 zr_props.py 복사 (29편 yg_props.py 까지 깔린 엔진)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("zr_cat") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("zr_props.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end zr_props", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end zr_props"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# zr_props", """# zr_props (37편, engine_ext/zr_props_install.py)
try:
    import zr_props as _zrp
    BUILDERS.update(_zrp.BUILDERS)
    SIZES.update(_zrp.SIZES)
except ImportError as _e:
    print("zr_props:", _e)
# end zr_props
""")
print("zr_props installed ->", eng)
