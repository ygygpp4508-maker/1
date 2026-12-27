#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/37편_측정기가_고장_난_줄_알았다/work"; X=/home/user/r37/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/zr_*.{py,json} "$d"/make_sfx_zr.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/zr_tex" ] && mkdir -p $X/zr_tex && cp "$d"/zr_tex/* $X/zr_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/zr_* $X/setlib/
done
cd $X
for f in zr_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E zr:yo,extra 2>&1 | tail -1
[ -f zr_faces.py ] && $PY zr_faces.py $E 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in zr_cast.py zr_cast_b.py ; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/37편 효과음·음악/sfx/"*.wav $E/assets/sfx/
