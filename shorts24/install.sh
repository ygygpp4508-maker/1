#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/24편_무인도에_떨어진_라이벌_둘/work"; X=/home/user/1/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/*.{py,json}; do [ -f "$p" ] && [ "$(basename "$p")" != check.py ] && cp "$p" $X/; done
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/mu_* $X/setlib/
done
cd $X
for f in mu_*install*.py; do echo "- $f"; $PY $f $E 2>&1 | tail -1; done
if [ "$1" != nocast ] && [ -f mu_cast.py ]; then $PY make_faces_mu.py $E 2>&1 | tail -1; $PY mu_cast.py $E 2>&1 | tail -2; fi
cp "$W/24편 효과음/sfx/"*.wav $E/assets/sfx/
