#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/25편_하루_먼저_오는_신문/work"; X=/home/user/1/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/*.{py,json}; do [ -f "$p" ] && [ "$(basename "$p")" != check.py ] && cp "$p" $X/; done
  [ -d "$d/nw_paper_art" ] && cp -r "$d/nw_paper_art" $X/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/nw_* $X/setlib/
done
cd $X
for f in nw_*install*.py; do echo "- $f"; $PY $f $E 2>&1 | tail -1; done
if [ "$1" != nocast ] && [ -f nw_cast.py ]; then $PY make_faces_nw.py $E 2>&1 | tail -1; $PY nw_cast.py $E 2>&1 | tail -2; fi
cp "$W/25편 효과음·음악/sfx/"*.wav $E/assets/sfx/
