# -*- coding: utf-8 -*-
import os
from story import LINES
N = dict(narr="해솔(내레이션)", hs="해솔", bm="보미", tj="탑 주인", nu="누나", kg="임금님", kd="기계(속의 아이들)")
O = "/mnt/project-files/42편_답을_다_아는데_0점_맞는_아이/"
os.makedirs(O + "work", exist_ok=True)
H = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "head.md"), encoding="utf8").read()
open(O + "대본.md", "w", encoding="utf8").write(H + "".join("| %d | %s | %s |\n" % (i + 1, N[l["spk"]], l["cap"]) for i, l in enumerate(LINES)))
