#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/40편_도둑_100명이_갇힌_금고/work"; X=/home/user/r40/engine_ext; E=/home/user/e40/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/vt_*.{py,json} "$d"/make_sfx_kk.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/vt_tex" ] && mkdir -p $X/vt_tex && cp "$d"/vt_tex/* $X/vt_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/vt_* $X/setlib/
done
cd $X
for f in vt_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E vt:bg,kg,extra 2>&1 | tail -1
[ -f vt_faces.py ] && $PY vt_faces.py $E 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in vt_cast.py vt_cast_b.py ; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/40편 효과음·음악/sfx/"*.wav $E/assets/sfx/
