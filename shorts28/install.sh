#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/28편_해적왕의_보물_상자/work"; X=/home/user/1/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/pk_*.{py,json} "$d"/make_sfx_pk.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/pk_tex" ] && mkdir -p $X/pk_tex && cp "$d"/pk_tex/* $X/pk_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/pk_* $X/setlib/
done
cd $X
for f in pk_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E pk:maru,gramp,cap,extra 2>&1 | tail -1
if [ "$1" != nocast ] && [ -f pk_cast.py ]; then $PY pk_cast.py $E 2>&1 | tail -2; fi
cp "$W/28편 효과음/sfx/"*.wav $E/assets/sfx/
