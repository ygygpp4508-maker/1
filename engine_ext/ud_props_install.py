# -*- coding: utf-8 -*-
"""30편 소품(ud_props.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python ud_props_install.py <engine_root>

- render/ 에 ud_props.py 복사 (29편 yg_props.py 까지 깔린 엔진)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("ud_box") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("ud_props.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end ud_props", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end ud_props"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# ud_props", """# ud_props (30편, engine_ext/ud_props_install.py)
try:
    import ud_props as _udp
    BUILDERS.update(_udp.BUILDERS)
    SIZES.update(_udp.SIZES)
except ImportError as _e:
    print("ud_props:", _e)
# end ud_props
""")
print("ud_props installed ->", eng)
