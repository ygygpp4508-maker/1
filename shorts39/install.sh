#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/39편_방패만_100개_든_기사/work"; X=/home/user/repo/engine_ext; E=/home/user/e39/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/sd_*.{py,json} "$d"/make_sfx_kk.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/sd_tex" ] && mkdir -p $X/sd_tex && cp "$d"/sd_tex/* $X/sd_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/sd_* $X/setlib/
done
cd $X
for f in sd_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E sd:br,ro,extra 2>&1 | tail -1
[ -f sd_faces.py ] && $PY sd_faces.py $E 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in sd_cast.py sd_cast_b.py ; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/39편 효과음·음악/sfx/"*.wav $E/assets/sfx/
