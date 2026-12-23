#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/29편_으르렁산의_전설의_열매/work"; X=/home/user/1/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/yg_*.{py,json} "$d"/make_sfx_yg.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/yg_tex" ] && mkdir -p $X/yg_tex && cp "$d"/yg_tex/* $X/yg_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/yg_* $X/setlib/
done
cd $X
for f in yg_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E yg:mujin,sodam,bello,extra 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in yg_cast.py yg_cast_b.py; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/29편 효과음/sfx/"*.wav $E/assets/sfx/
