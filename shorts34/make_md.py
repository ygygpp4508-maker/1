# -*- coding: utf-8 -*-
"""대본.md 만들기: 머리말 + story.py 의 줄 표."""
import os

from story import LINES

N = dict(narr="제비(내레이션)", jb="제비", jo="십 년 뒤 제비", bk="빵집 아저씨", sm="대장장이", kd="꼬마", gr="할머니", ft="벽의 옛글", nw="새로 온 아이")
HERE = os.path.dirname(os.path.abspath(__file__))
t = open(os.path.join(HERE, "대본_머리말.md"), encoding="utf8").read()
t += "".join("| %d | %s | %s |\n" % (i + 1, N[ln["spk"]], ln["cap"]) for i, ln in enumerate(LINES))
open("/mnt/project-files/34편_세상에서_제일_약한_자물쇠/대본.md", "w", encoding="utf8").write(t)
print(len(LINES))
