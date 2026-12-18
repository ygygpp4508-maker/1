#!/bin/bash
# 9편 완성본 합치기: 장면 mp4(렌더 창들) 또는 /tmp/main9/<i>/frames -> clip/segs/<i> (+bake 다시 계산) -> 색보정·효과음 믹스
# -> overlay.py (1080x1920 업스케일 + 아래 자막 + 끝 페이드)
# usage: RES=/tmp/res bash final.sh
set -e
E=/home/user/eng/bounce; C=$E/clips/answer_night; RES=${RES:-/tmp/res}
for i in $(seq 0 43); do
  d=$C/segs/$i; rm -rf $d; mkdir -p $d/frames
  m=$RES/seg_$(printf %02d $i).mp4
  if [ -f "$m" ]; then
    ffmpeg -v error -i "$m" -start_number 1 $d/frames/%04d.png
  else
    cp /tmp/main9/$i/frames/*.png $d/frames/
  fi
  (cd $E && SEG=$i /tmp/bvenv/bin/python run.py clips/answer_night/story.py --out $d --curves > $d/bake.log 2>&1)
  echo "seg $i $(ls $d/frames | wc -l)"
done
cd $E && /tmp/bvenv/bin/python tools/story_render.py clips/answer_night --only-post --grade ng_cold 2>&1 | tail -3
cd /home/user/repo/shorts9 && /tmp/bvenv/bin/python overlay.py $C /tmp/fonts /tmp/final9.mp4 3
