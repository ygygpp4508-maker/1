# -*- coding: utf-8 -*-
"""25편 시계탑 소품(nw_tower.py)을 엔진에 설치 (여러 번 실행해도 안전). nw_installa.py 에서 불러도 되고 따로 실행해도 된다.

    python nw_tower_install.py <engine_root>

- render/ 에 nw_tower.py 복사 (game_props, tw_props, mu_raft 의 도우미를 씀: 24편 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("nw_tower") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("nw_tower.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end nw_tower", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end nw_tower"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# nw_tower", """# nw_tower (25편, engine_ext/nw_tower_install.py)
try:
    import nw_tower as _nwt
    BUILDERS.update(_nwt.BUILDERS)
    SIZES.update(_nwt.SIZES)
except ImportError as _e:
    print("nw_tower:", _e)
# end nw_tower
""")
print("nw_tower installed ->", eng)
