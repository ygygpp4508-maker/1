# -*- coding: utf-8 -*-
"""37편 괴물 허기(zr_mon.py)을 엔진에 설치 (여러 번 실행해도 안전).

    python zr_mon_install.py <engine_root>

- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("zr_mon") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("zr_mon.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end zr_mon", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end zr_mon"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# zr_mon", """# zr_mon (37편, engine_ext/zr_mon_install.py)
try:
    import zr_mon as _zrm
    BUILDERS.update(_zrm.BUILDERS)
    SIZES.update(_zrm.SIZES)
except ImportError as _e:
    print("zr_mon:", _e)
# end zr_mon
""")
print("zr_mon installed ->", eng)
