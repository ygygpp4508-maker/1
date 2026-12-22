# -*- coding: utf-8 -*-
"""21편 "매일 아침 직업이 바뀌는 마을" 세트 확장을 엔진(render_pack/20 위, hp_ 포함)에 설치. 여러 번 실행해도 안전.

    python jb_install.py <engine_root>

- render/: jb_kit.py (룩·부품), setlib/jb_*.py (+ .json)
- sets.py 끝에서 jb_kit import (jb_ 룩 등록)
- core/propinfo.py 에 왕좌 자리 SEATS["jb_throne"]["throne"] = (0, -13.4, 0, 2.55) 등록 (sit "on")
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
eng = sys.argv[1]
R = os.path.join(eng, "bounce", "render")
shutil.copy(os.path.join(HERE, "jb_kit.py"), R)
for f in sorted(os.listdir(os.path.join(HERE, "setlib"))):
    if f.startswith("jb_") and f.endswith((".py", ".json")):
        shutil.copy(os.path.join(HERE, "setlib", f), os.path.join(R, "setlib"))


def put_block(path, tag, code):
    """'# >>> tag' .. '# <<< tag' 블록만 바꿔 넣음 (뒤에 다른 창이 덧붙인 내용은 건드리지 않음)."""
    a, b = "# >>> %s\n" % tag, "# <<< %s\n" % tag
    t = open(path, encoding="utf8").read()
    if a in t and b in t:
        t = t[:t.index(a)] + t[t.index(b) + len(b):]
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n" + a + code + b)


put_block(os.path.join(R, "sets.py"), "jb looks (21편)", """try:
    import jb_kit as _jbk  # noqa: F401  (registers jb_ looks)
except Exception as _e:
    print("jb_kit:", _e)
""")
put_block(os.path.join(eng, "bounce", "core", "propinfo.py"), "jb seats (21편)",
          'SEATS["jb_throne"] = {"throne": (0.0, -13.4, 0.0, 2.55)}\n')
print("jb installed ->", eng)
