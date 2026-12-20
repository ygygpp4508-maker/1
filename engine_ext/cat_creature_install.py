# -*- coding: utf-8 -*-
"""16편 고양이·괴물 설치 (여러 번 실행해도 안전).  python cat_creature_install.py <engine_root> [--no-cast]
- render/cat_creature.py 복사 + kingdom_props 끝에서 BUILDERS/SIZES 합침 (고양이 호떡 자세들, curse_ribbon)
- 인물: ct_monsters.py (ct_skel0~3, ct_yahon) + 표정 ct_skel_<표정>, ct_yahon_<표정>
"""
import os
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
shutil.copy(os.path.join(HERE, "cat_creature.py"), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end " + marker[2:], i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end " + marker[2:]):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# cat_creature", """# cat_creature (16편 고양이 호떡)
try:
    import cat_creature as _cc
    BUILDERS.update(_cc.BUILDERS)
    SIZES.update(_cc.SIZES)
except ImportError as _e:
    print("cat_creature:", _e)
# end cat_creature
""")
if "--no-cast" not in sys.argv:
    subprocess.run([sys.executable, os.path.join(HERE, "ct_monsters.py"), eng], check=True)
print("cat_creature installed ->", eng)
