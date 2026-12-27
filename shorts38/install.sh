#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/38편_사기꾼_사부의_진짜_제자/work"; X=/home/user/r38/engine_ext; E=/home/user/e38/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/kk_*.{py,json} "$d"/make_sfx_kk.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/kk_tex" ] && mkdir -p $X/kk_tex && cp "$d"/kk_tex/* $X/kk_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/kk_* $X/setlib/
done
cd $X
for f in kk_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E kk:hp,sl,extra 2>&1 | tail -1
[ -f kk_faces.py ] && $PY kk_faces.py $E 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in kk_cast.py kk_cast_b.py ; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/38편 효과음·음악/sfx/"*.wav $E/assets/sfx/
