#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/41편_범인이_탐정을_고용했다/work"; X=/home/user/r41/engine_ext; E=/home/user/e41/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/yr_*.{py,json} "$d"/make_sfx_vt.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/yr_tex" ] && mkdir -p $X/yr_tex && cp "$d"/yr_tex/* $X/yr_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/yr_* $X/setlib/
done
cd $X
for f in yr_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E yr:hs,hk,extra 2>&1 | tail -1
[ -f yr_faces.py ] && $PY yr_faces.py $E 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in yr_cast.py yr_cast_b.py ; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/41편 효과음·음악/sfx/"*.wav $E/assets/sfx/
