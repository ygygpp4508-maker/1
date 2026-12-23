#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/31편_무덤에서_깨어난_왕의_첫_출근/work"; X=/home/user/1/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/kw_*.{py,json} "$d"/make_sfx_kw.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/kw_tex" ] && mkdir -p $X/kw_tex && cp "$d"/kw_tex/* $X/kw_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/kw_* $X/setlib/
done
cd $X
for f in kw_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E kw:king,nare,kong,extra 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in kw_cast.py kw_cast_b.py; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/31편 효과음/sfx/"*.wav $E/assets/sfx/
