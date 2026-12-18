#!/bin/bash
# usage: pv.sh seg...  -> /tmp/pv7/<seg>/frames (2 frames per seg, 540x960 s8 final)
cd /home/user/eng/bounce
for i in "$@"; do
  n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('/tmp/pv7/$i/bake.json'))['frames']))")
  a=$(( n/4 > 0 ? n/4 : 1 )); st=$(( n/2 > 0 ? n/2 : 1 ))
  FSTEP=$st SEG=$i /tmp/bvenv/bin/python run.py clips/hourglass_world/story.py --out /tmp/pv7/$i --res 540x960 --samples 8 --quality final --frames $a-$n --sheet-only > /tmp/pv7/$i.log 2>&1
  echo "seg $i done $(ls /tmp/pv7/$i/frames | wc -l)"
done
