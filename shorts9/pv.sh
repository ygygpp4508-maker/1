#!/bin/bash
# usage: CLIP=answer_night OUT=/tmp/pv9 pv.sh seg...  -> $OUT/<seg>/frames (frames at 1/4, 3/4 of the beat, + mid for long beats)
# 540x960 samples 8 final (미리보기도 본 렌더와 같은 final 품질로 확인)
cd /home/user/eng/bounce
CLIP=${CLIP:-answer_night}; OUT=${OUT:-/tmp/pv9}
for i in "$@"; do
  mkdir -p $OUT/$i
  SEG=$i /tmp/bvenv/bin/python run.py clips/$CLIP/story.py --out $OUT/$i --curves > $OUT/$i.log 2>&1
  n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$OUT/$i/bake.json'))['frames']))")
  a=$(( n/5 > 0 ? n/5 : 1 )); st=$(( n*3/10 > 0 ? n*3/10 : 1 ))
  FSTEP=$st SEG=$i /tmp/bvenv/bin/python run.py clips/$CLIP/story.py --out $OUT/$i --res 540x960 --samples 8 --quality final --frames $a-$n --sheet-only >> $OUT/$i.log 2>&1
  echo "seg $i n=$n frames $(ls $OUT/$i/frames 2>/dev/null | wc -l) $(grep -c Traceback $OUT/$i.log)"
done
