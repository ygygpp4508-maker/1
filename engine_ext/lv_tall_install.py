# -*- coding: utf-8 -*-
"""32편: avatar.json 의 height(키)를 몸 전체 크기로 적용 (lv_ 인물만). 두 번 실행해도 안전.
usage: python lv_tall_install.py <engine_root>"""
import os
import sys

p = os.path.join(sys.argv[1], "bounce", "tools", "plan_story.py")
s = open(p, encoding="utf8").read()
OLD = "        actors[name] = S.actor(name, avatar=cast.get(name, name), x=x, y=y, yaw=yaw)\n"
NEW = OLD + "        _lv_height(actors[name], cast.get(name, name))      # 32편\n"
FN = '''
def _lv_height(a, avatar):
    """32편: lv_ 인물의 키 (avatar.json height) 를 장면 내내 몸 크기로."""
    if not avatar.startswith("lv_"):
        return
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "assets", "avatars_classic", avatar, "avatar.json")
    with open(p, encoding="utf8") as f:
        h = float(re.search(r'"height":\\s*([\\d.]+)', f.read(400)).group(1))
    if abs(h - 1.0) > 1e-3:
        a.tall_keys = [(-99.0, h, 0.0)]


'''
if "_lv_height" not in s:
    assert s.count(OLD) == 1
    s = s.replace(OLD, NEW)
    i = s.index("\ndef ")
    s = s[:i] + FN + s[i + 1:]
    for m in ("import os\n", "import re\n"):
        if m not in s and m.strip().split()[1] not in s[:i].split("import", 1)[1].split("\n")[0]:
            s = s.replace("import json", m + "import json", 1)
    open(p, "w", encoding="utf8").write(s)
print("lv height installed ->", sys.argv[1])
