#!/bin/bash
# 작업 서버 재시작 후 본 렌더 이어 돌리기: 깨진 프레임 지우고, 덜 끝난 장면만 3줄로 RESUME
rm -rf /tmp/blender_*
cd /home/user/1/shorts8
/tmp/bvenv/bin/python - <<'P'
import glob, os
from PIL import Image
for f in glob.glob('/tmp/main8/*/frames/*.png'):
    try:
        Image.open(f).load()
    except Exception:
        print('bad', f); os.remove(f)
P
inc=""
for i in $(seq 0 44); do
  if [ -f /tmp/main8/$i/bake.json ]; then
    t=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('/tmp/main8/$i/bake.json'))['frames']))")
    h=$(ls /tmp/main8/$i/frames 2>/dev/null | wc -l); [ "$h" -lt "$t" ] && inc="$inc $i"
  else inc="$inc $i"; fi
done
echo "incomplete:$inc"
a="";b="";c="";k=0
for i in $inc; do case $((k%3)) in 0) a="$a $i";; 1) b="$b $i";; 2) c="$c $i";; esac; k=$((k+1)); done
for L in "$a" "$b" "$c"; do [ -n "$L" ] && setsid nohup ./main.sh $L >> /tmp/main8/relane.log 2>&1 < /dev/null & done
