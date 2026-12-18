#!/bin/bash
# 본 렌더: 장면별 720x1280 s8 final, 이어 돌리기 가능 (RESUME=1 CHUNK=12)
cd /home/user/eng/bounce
for i in "$@"; do
  RESUME=1 CHUNK=12 SEG=$i /tmp/bvenv/bin/python run.py clips/hourglass_world/story.py --out /tmp/main7/$i --res 720x1280 --samples 8 --quality final --sheet-only > /tmp/main7/$i.log 2>&1
  echo "seg $i $(tail -1 /tmp/main7/$i.log) $(ls /tmp/main7/$i/frames 2>/dev/null | wc -l)"
done
