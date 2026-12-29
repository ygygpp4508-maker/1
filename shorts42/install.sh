#!/bin/bash
# 도우미 창 결과를 engine_ext 와 엔진에 설치. usage: bash install.sh
W="/mnt/project-files/42편_답을_다_아는데_0점_맞는_아이/work"; X=/home/user/r42/engine_ext; E=/home/user/e42/eng; PY=/tmp/bvenv/bin/python
for d in "$W"/*/code; do
  [ -d "$d" ] || continue
  for p in "$d"/zt_*.{py,json} "$d"/make_sfx_zt.py; do [ -f "$p" ] && cp "$p" $X/; done
  [ -d "$d/zt_tex" ] && mkdir -p $X/zt_tex && cp "$d"/zt_tex/* $X/zt_tex/
  mkdir -p $X/setlib; [ -d "$d/setlib" ] && cp "$d"/setlib/zt_* $X/setlib/
done
cd $X
sed -i 's/_look("zt_hall_dark", zt="dark", exposure=0.02, sat=1.02/_look("zt_hall_dark", zt="dark", exposure=0.34, sat=1.10/;s/color="#7484a8", strength=0.56/color="#989cac", strength=0.60/;s/_look("zt_hall_warm", zt="warm", exposure=0.02/_look("zt_hall_warm", zt="warm", exposure=0.16/' zt_kita.py      # 얼굴이 회색으로 가라앉지 않게
sed -i "s/_glyph(q, ch, 2.42, NAVY/_glyph(q, ch, 2.0, NAVY/" zt_close.py      # 암호 큰 글자가 종이 밖으로 안 나가게
for f in zt_*install*.py; do [ -f "$f" ] && echo "- $f" && $PY $f $E 2>&1 | tail -1; done
$PY make_faces_rb.py $E zt:hs,nu,bm,extra 2>&1 | tail -1
[ -f zt_faces.py ] && $PY zt_faces.py $E 2>&1 | tail -1
if [ "$1" != nocast ]; then for f in zt_cast.py zt_cast_b.py ; do [ -f $f ] && $PY $f $E 2>&1 | tail -2; done; fi
cp "$W/42편 효과음·음악/sfx/"*.wav $E/assets/sfx/
