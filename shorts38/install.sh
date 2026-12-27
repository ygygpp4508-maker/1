#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/38편_죽은_척만_하는_최강_헌터/work"; X=/home/user/r38/engine_ext; E=/home/user/e38/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/jj_*.{py,json} "$d"/make_sfx_jj.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/jj_tex" ] && mkdir -p $X/jj_tex && cp "$d"/jj_tex/* $X/jj_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/jj_* $X/setlib/
done
cd $X
for f in jj_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E jj:dj,extra 2>&1 | tail -1
[ -f jj_faces.py ] && $PY jj_faces.py $E 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in jj_cast.py jj_cast_b.py ; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/38편 효과음·음악/sfx/"*.wav $E/assets/sfx/
