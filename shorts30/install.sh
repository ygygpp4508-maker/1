#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/30편_드래곤을_중고로_샀어요/work"; X=/home/user/1/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/ud_*.{py,json} "$d"/make_sfx_ud.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/ud_tex" ] && mkdir -p $X/ud_tex && cp "$d"/ud_tex/* $X/ud_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/ud_* $X/setlib/
done
cd $X
for f in ud_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E ud:narae,sebin,extra 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in ud_cast.py ud_cast_b.py; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/30편 효과음/sfx/"*.wav $E/assets/sfx/
