#!/bin/bash
# 본 렌더: 장면별 720x1280 s8 final, 이어 돌리기 가능 (RESUME=1 CHUNK=12)
cd /home/user/eng/bounce
for i in "$@"; do
  RESUME=1 CHUNK=12 SEG=$i /tmp/bvenv/bin/python run.py clips/ninja_wind/story.py --out /home/user/main13/$i --res 720x1280 --samples 8 --quality final --sheet-only > /home/user/main13/$i.log 2>&1
  echo "seg $i $(tail -1 /home/user/main13/$i.log) $(ls /home/user/main13/$i/frames 2>/dev/null | wc -l)"
done
