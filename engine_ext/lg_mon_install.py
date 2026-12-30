# -*- coding: utf-8 -*-
"""43편 몽실이(lg_mon.py)을 엔진에 설치 (여러 번 실행해도 안전).

    python lg_mon_install.py <engine_root>

- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("lg_mon") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("lg_mon.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end lg_mon", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end lg_mon"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# lg_mon", """# lg_mon (43편, engine_ext/lg_mon_install.py)
try:
    import lg_mon as _lgm
    BUILDERS.update(_lgm.BUILDERS)
    SIZES.update(_lgm.SIZES)
except ImportError as _e:
    print("lg_mon:", _e)
# end lg_mon
""")
print("lg_mon installed ->", eng)
