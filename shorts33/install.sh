#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/33편_눈사람의_여름휴가/work"; X=/home/user/r33/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/sv_*.{py,json} "$d"/make_sfx_sv.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/sv_tex" ] && mkdir -p $X/sv_tex && cp "$d"/sv_tex/* $X/sv_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/sv_* $X/setlib/
done
cd $X
for f in sv_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E sv:on,mung,extra 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in sv_cast.py sv_cast_b.py sv_mung.py; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/33편 효과음/sfx/"*.wav $E/assets/sfx/
