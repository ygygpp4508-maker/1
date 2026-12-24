# -*- coding: utf-8 -*-
"""34편 세트A(wl_square)를 29편까지의 엔진 위에 설치 (yg_kita, yg_kitb 필요). 여러 번 실행해도 안전.

    python wl_installa.py <engine_root>
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
for f in ("wl_kita.py",):
    shutil.copy(os.path.join(HERE, f), R)
for s in ("wl_square",):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# wl looks A begin", "# wl looks A end", """
try:
    import wl_kita as _wla  # noqa: F401  (registers wl_square looks)
except Exception as _e:
    print("wl_kita:", _e)
""")
print("wl sets A installed ->", sys.argv[1])

# 해 그림자 가장자리를 부드럽게 하는 선택값 (룩의 sun 에 jitter=True)
p = os.path.join(R, "sets.py")
t = open(p, encoding="utf8").read()
o = 's["angle"], s.get("shadow", True))'
if o in t and "use_shadow_jitter" not in t:
    open(p, "w", encoding="utf8").write(t.replace(o, o + '.data.use_shadow_jitter = bool(s.get("jitter"))', 1))
