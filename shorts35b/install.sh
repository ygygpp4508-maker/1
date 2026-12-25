#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/35편_인간은_나_하나뿐인_로봇_학교/work"; X=/home/user/r35/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/rs_*.{py,json,npz} "$d"/make_sfx_rs.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/rs_tex" ] && mkdir -p $X/rs_tex && cp "$d"/rs_tex/* $X/rs_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/rs_* $X/setlib/
done
cd $X
for f in rs_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E rs:ec,extra 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in rs_cast.py rs_cast_b.py ; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/35편 효과음/sfx/"*.wav $E/assets/sfx/
