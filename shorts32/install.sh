#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/32편_1분_뒤가_보이는_안경/work"; X=/home/user/1/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/mg_*.{py,json} "$d"/make_sfx_mg.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/mg_tex" ] && mkdir -p $X/mg_tex && cp "$d"/mg_tex/* $X/mg_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/mg_* $X/setlib/
done
cd $X
for f in mg_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
[ -f "$E/.mgfaces32" ] || $PY make_faces_rb.py $E mg:hero,girl,teach,kid,extra 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in mg_cast.py mg_cast_b.py; do $PY $f $E 2>&1 | tail -1 & done; wait; fi
cp "$W/32편 효과음/sfx/"*.wav $E/assets/sfx/
