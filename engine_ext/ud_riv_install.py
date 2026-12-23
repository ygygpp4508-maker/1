# -*- coding: utf-8 -*-
"""30편 판매자·새 드래곤 소품(ud_riv.py)을 엔진에 설치 (여러 번 실행해도 안전).

    python ud_riv_install.py <engine_root>

- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("ud_seller") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("ud_riv.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end ud_riv", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end ud_riv"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# ud_riv", """# ud_riv (30편, engine_ext/ud_riv_install.py)
try:
    import ud_riv as _udr
    BUILDERS.update(_udr.BUILDERS)
    SIZES.update(_udr.SIZES)
except ImportError as _e:
    print("ud_riv:", _e)
# end ud_riv
""")
print("ud_riv installed ->", eng)
