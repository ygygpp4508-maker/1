# -*- coding: utf-8 -*-
"""36편 세트C(fk_out·fk_dig·fk_vill)를 34편까지 풀린 엔진 위에 설치 (31편 kw_kita, 27편 yg_kita 필요). 여러 번 실행해도 안전.

    python fk_installc.py <engine_root>

core/propinfo.py 에 앉는 자리 SEATS["fk_vill"] v0..v5 등록 (앉는 면 1.2, +y 를 봄).
"""
import os
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
B = os.path.join(sys.argv[1], "bounce")
R = os.path.join(B, "render")
shutil.copy(os.path.join(HERE, "fk_kitc.py"), R)
for s in ("fk_out", "fk_dig", "fk_dig2", "fk_vill"):
    for e in (".py", ".json"):
        shutil.copy(os.path.join(HERE, "setlib", s + e), os.path.join(R, "setlib"))


def block(path, begin, end, code):
    t = open(path, encoding="utf8").read()
    if begin in t:                                        # 자기 구간만 지우고 다시 씀
        t = t[:t.index(begin)].rstrip() + "\n" + t[t.index(end) + len(end):].lstrip("\n")
    open(path, "w", encoding="utf8").write(t.rstrip() + "\n\n\n%s\n%s\n%s\n" % (begin, code.strip(), end))


block(os.path.join(R, "sets.py"), "# fk looks C begin", "# fk looks C end", """
try:
    import fk_kitc as _fkc  # noqa: F401  (registers fk_out / fk_dig / fk_vill looks)
except Exception as _e:
    print("fk_kitc:", _e)
""")
seats = {"v%d" % i: (3.75 - 1.5 * i, -1.9, 0.0, 1.2) for i in range(6)}
block(os.path.join(B, "core", "propinfo.py"), "# fk seats C begin", "# fk seats C end", 'SEATS["fk_vill"] = %r' % seats)
print("fk sets C installed ->", sys.argv[1])
