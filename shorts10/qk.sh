#!/bin/bash
# 빠른 구도 확인: 장면마다 가운데 1장 (270x480 samples 4)
cd /home/user/eng/bounce
CLIP=${CLIP:-origin_wand}; OUT=${OUT:-/tmp/qk10}
for i in "$@"; do
  mkdir -p $OUT/$i; rm -f $OUT/$i/frames/*.png
  SEG=$i /tmp/bvenv/bin/python run.py clips/$CLIP/story.py --out $OUT/$i --curves > $OUT/$i.log 2>&1
  n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$OUT/$i/bake.json'))['frames']))")
  a=$(( n*3/5 > 0 ? n*3/5 : 1 ))
  SEG=$i /tmp/bvenv/bin/python run.py clips/$CLIP/story.py --out $OUT/$i --res 270x480 --samples 4 --quality final --frames $a-$a --sheet-only >> $OUT/$i.log 2>&1
  echo "seg $i n=$n $(ls $OUT/$i/frames 2>/dev/null | wc -l) $(grep -c Traceback $OUT/$i.log)"
done
