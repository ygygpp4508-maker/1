# -*- coding: utf-8 -*-
"""24편 소품(mu_isle.py)을 엔진에 설치 (여러 번 실행해도 안전). mu_installa.py 에서 불러도 되고 따로 실행해도 된다.

    python mu_isle_install.py <engine_root>

- render/ 에 mu_isle.py 복사 (game_props.py 의 도우미를 씀: 15편 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("mu_boar") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("mu_isle.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end mu_isle", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end mu_isle"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# mu_isle", """# mu_isle (24편, engine_ext/mu_isle_install.py)
try:
    import mu_isle as _mui
    BUILDERS.update(_mui.BUILDERS)
    SIZES.update(_mui.SIZES)
except ImportError as _e:
    print("mu_isle:", _e)
# end mu_isle
""")
print("mu_isle installed ->", eng)
