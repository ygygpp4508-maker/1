#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/26편_졸업_사진_속_모르는_아이/work"; X=/home/user/1/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/*.{py,json}; do [ -f "$p" ] && [ "$(basename "$p")" != check.py ] && cp "$p" $X/; done
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/gp_* $X/setlib/
done
cd $X
for f in gp_*install*.py; do echo "- $f"; $PY $f $E 2>&1 | tail -1; done
if [ "$1" != nocast ] && [ -f gp_cast.py ]; then $PY make_faces_gp.py $E 2>&1 | tail -1; $PY gp_cast.py $E 2>&1 | tail -2; fi
cp "$W/26편 효과음/sfx/"*.wav $E/assets/sfx/
