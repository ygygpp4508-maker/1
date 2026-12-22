# -*- coding: utf-8 -*-
"""23편 문 소품(dr_doors.py)을 엔진에 설치 (여러 번 실행해도 안전). dr_install 에서 불러도 되고 따로 실행해도 된다.

    python dr_doors_install.py <engine_root>

- render/ 에 dr_doors.py 복사 (game_props.py 의 도우미를 씀: 15편 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("dr_door_white") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("dr_doors.py",):
    shutil.copy(os.path.join(HERE, _f), R)


shutil.copytree(os.path.join(HERE, "dr_worlds"), os.path.join(R, "dr_worlds"), dirs_exist_ok=True)      # 문 안쪽 세상 그림 8장


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end dr_doors", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end dr_doors"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# dr_doors", """# dr_doors (23편, engine_ext/dr_doors_install.py)
try:
    import dr_doors as _drd
    BUILDERS.update(_drd.BUILDERS)
    SIZES.update(_drd.SIZES)
except ImportError as _e:
    print("dr_doors:", _e)
# end dr_doors
""")
print("dr_doors installed ->", eng)
