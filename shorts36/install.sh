#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/36편_밤마다_한_명이_가짜로_바뀌는_대피소/work"; X=/home/user/r36/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/fk_*.{py,json} "$d"/make_sfx_fk.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/fk_tex" ] && mkdir -p $X/fk_tex && cp "$d"/fk_tex/* $X/fk_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/fk_* $X/setlib/
done
cd $X
for f in fk_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E fk:sb,extra 2>&1 | tail -1
[ -f fk_faces.py ] && $PY fk_faces.py $E 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in fk_cast.py fk_cast_b.py ; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/36편 효과음/sfx/"*.wav $E/assets/sfx/
