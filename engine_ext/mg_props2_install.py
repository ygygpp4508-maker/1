# -*- coding: utf-8 -*-
"""32편 소품2(mg_props2.py)을 엔진에 설치 (여러 번 실행해도 안전). 세트 설치와 따로 실행해도 된다.

    python mg_props2_install.py <engine_root>

- render/ 에 mg_props2.py, mg_desk_part.py, mg_digits.json 복사 (game_props, tw_props, yg_props 의 도우미를 씀: 31편 묶음까지 깐 엔진에 이미 있음)
- kingdom_props.py 끝에서 BUILDERS / SIZES 에 합침 → proplib.build("mg_desk") 등과 propinfo 크기·손 자리에 바로 쓰임
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
for _f in ("mg_props2.py", "mg_desk_part.py", "mg_digits.json"):
    shutil.copy(os.path.join(HERE, _f), R)


def append_once(path, marker, code):
    t = open(path, encoding="utf8").read()
    if marker in t:
        i = t.index(marker)
        j = t.find("# end mg_props2", i)
        t = t[:i].rstrip() + "\n" + (t[j + len("# end mg_props2"):] if j >= 0 else "")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n" + code)


append_once(os.path.join(R, "kingdom_props.py"), "# mg_props2", """# mg_props2 (32편, engine_ext/mg_props2_install.py)
try:
    import mg_props2 as _mgp2
    BUILDERS.update(_mgp2.BUILDERS)
    SIZES.update(_mgp2.SIZES)
except ImportError as _e:
    print("mg_props2:", _e)
# end mg_props2
""")
# 앉는 자리: 장면에 mg_desk 소품이 있으면 sit "desk" (두 벌이면 "desk2" 가 둘째) 로 앉음. 소품을 옮기고 돌리면 자리도 따라감.
p = os.path.join(eng, "bounce", "core", "propinfo.py")
t = open(p, encoding="utf8").read()
MARK, HOOK = "    # mg_desk seat (32편)\n", "    x, y, yaw, h = SEATS[set_name][name]\n"
if MARK not in t:
    assert t.count(HOOK) == 1, "propinfo.seat 모양이 다름"
    t = t.replace(HOOK, MARK + """    if name.startswith("desk") and name[4:].isdigit() | (name == "desk") and name not in SEATS.get(set_name, {}):
        ds = [q for q in props if q.get("prop") == "mg_desk"]
        k = int(name[4:] or 1) - 1
        if k < len(ds):
            q = ds[k]
            return dict(x=q["pos"][0], y=q["pos"][1], yaw=q.get("yaw", 0), h=1.0 * q.get("scale", 1.0))
        raise ValueError("sit on %r: the beat has no mg_desk prop" % name)
""" + HOOK)
    open(p, "w", encoding="utf8").write(t)
print("mg_props2 installed ->", eng)
