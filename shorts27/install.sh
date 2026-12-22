#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/27편_재채기하면_1년이_지나가요/work"; X=/home/user/1/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/*.{py,json}; do [ -f "$p" ] && [ "$(basename "$p")" != check.py ] && cp "$p" $X/; done
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/ac_* $X/setlib/
done
cd $X
for f in ac_*install*.py; do echo "- $f"; $PY $f $E 2>&1 | tail -1; done
if [ "$1" != nocast ] && [ -f ac_cast.py ]; then $PY make_faces_gp.py $E 2>&1 | tail -1; $PY ac_cast.py $E 2>&1 | tail -2; fi
$PY fix_tears.py $E
cp "$W/27편 효과음/sfx/"*.wav $E/assets/sfx/
