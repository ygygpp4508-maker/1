# -*- coding: utf-8 -*-
"""26편 사진 소품(gp_photo.py + gp_photos 그림)을 엔진에 설치 (여러 번 실행해도 안전). gp_installa.py 에서 불러도 되고 따로 실행해도 된다.

    python gp_photo_install.py <engine_root>

- render/ 에 gp_photo.py, gp_photos/ 복사 (game_props.py 의 도우미를 씀: 15편 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("gp_photo") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("gp_photo.py",):
    shutil.copy(os.path.join(HERE, _f), R)

shutil.copytree(os.path.join(HERE, "gp_photos"), os.path.join(R, "gp_photos"), dirs_exist_ok=True)      # 사진 그림


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end gp_photo", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end gp_photo"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# gp_photo", """# gp_photo (26편, engine_ext/gp_photo_install.py)
try:
    import gp_photo as _gpp
    BUILDERS.update(_gpp.BUILDERS)
    SIZES.update(_gpp.SIZES)
except ImportError as _e:
    print("gp_photo:", _e)
# end gp_photo
""")
print("gp_photo installed ->", eng)
