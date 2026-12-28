# -*- coding: utf-8 -*-
"""38편 능력 효과(kk_fx.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python kk_fx_install.py <engine_root>

- render/ 에 kk_fx.py 복사 (game_props, tw_props, dr_props, gp_props 의 도우미를 씀: 26편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("kk_star") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("kk_fx.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end kk_fx", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end kk_fx"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# kk_fx", """# kk_fx (38편, engine_ext/kk_fx_install.py)
try:
    import kk_fx as _kkfx
    BUILDERS.update(_kkfx.BUILDERS)
    SIZES.update(_kkfx.SIZES)
except ImportError as _e:
    print("kk_fx:", _e)
# end kk_fx
""")
print("kk_fx installed ->", eng)
