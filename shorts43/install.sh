#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/43편_레벨_1만_뽑는_길드/work"; X=/home/user/r42/engine_ext; E=/home/user/e43/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/lg_*.{py,json} "$d"/make_sfx_lg.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/lg_tex" ] && mkdir -p $X/lg_tex && cp "$d"/lg_tex/* $X/lg_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/lg_* $X/setlib/
done
cd $X
for f in lg_mon_install.py $(ls lg_*install*.py | grep -v lg_mon_); do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E lg:cd,gm,gd,su,extra 2>&1 | tail -1
[ -f lg_faces.py ] && $PY lg_faces.py $E 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in lg_cast.py lg_cast_b.py ; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W"/43편*음악/sfx/*.wav $E/assets/sfx/ 2>/dev/null; true
