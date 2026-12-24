#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/32편_레벨이_거꾸로_내려가는_용사/work"; X=/home/user/1/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/lv_*.{py,json} "$d"/make_sfx_lv.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/lv_tex" ] && mkdir -p $X/lv_tex && cp "$d"/lv_tex/* $X/lv_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/lv_* $X/setlib/
done
cd $X
for f in lv_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E lv:hero,bami,gran,elder,maou,extra 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in lv_cast.py lv_cast_b.py; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/32편 효과음/sfx/"*.wav $E/assets/sfx/
