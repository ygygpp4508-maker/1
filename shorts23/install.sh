#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/23편_모든_문이_뒤섞인_날/work"; X=/home/user/1/engine_ext; E=/home/user/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/*.py; do [ -f "$p" ] && [ "$(basename $p)" != check.py ] && cp "$p" $X/; done 2>/dev/null; mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/dr_* $X/setlib/
  ls "$d"/dr_{home,bath,ice,desert,hub,sea,cloud}.* >/dev/null 2>&1 && for s in home bath ice desert hub sea cloud; do ls "$d"/dr_$s.* 2>/dev/null | xargs -r -I{} mv -f $X/$(basename {}) $X/setlib/ 2>/dev/null; cp "$d"/dr_$s.* $X/setlib/ 2>/dev/null; rm -f $X/dr_$s.py $X/dr_$s.json; done
done
[ -d "$W/23편 문 소품/code/dr_worlds" ] && cp -r "$W/23편 문 소품/code/dr_worlds" $X/
cd $X
for f in dr_installa dr_installb dr_doors_install dr_props_install; do [ -f $f.py ] && $PY $f.py $E 2>&1 | tail -1; done
if [ "$1" != "nocast" ] && [ -f dr_cast.py ]; then $PY make_faces_dr.py $E 2>&1 | tail -1; $PY dr_cast.py $E 2>&1 | tail -2; fi
cp make_sfx_dr.py /dev/null; cp "$W/23편 효과음/sfx/"*.wav $E/assets/sfx/
