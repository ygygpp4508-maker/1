#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/34편_세상에서_제일_약한_자물쇠/work"; X=/home/user/r34/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/wl_*.{py,json} "$d"/make_sfx_wl.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/wl_tex" ] && mkdir -p $X/wl_tex && cp "$d"/wl_tex/* $X/wl_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/wl_* $X/setlib/
done
cd $X
for f in wl_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E wl:on,mung,extra 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in wl_cast.py wl_cast_b.py wl_mung.py; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/34편 효과음/sfx/"*.wav $E/assets/sfx/
