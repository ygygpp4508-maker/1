# -*- coding: utf-8 -*-
"""39편 클로즈업 소품(sd_close.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python sd_close_install.py <engine_root>

- render/ 에 sd_close.py 복사 (kk_close, game_props 의 도우미를 씀: 38편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("sd_c_roan") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("sd_close.py",):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end sd_close", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end sd_close"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# sd_close", """# sd_close (39편, engine_ext/sd_close_install.py)
try:
    import sd_close as _sdc
    BUILDERS.update(_sdc.BUILDERS)
    SIZES.update(_sdc.SIZES)
except ImportError as _e:
    print("sd_close:", _e)
# end sd_close
""")
print("sd_close installed ->", eng)
