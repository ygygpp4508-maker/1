#!/bin/bash
# 10편 완성본 합치기: 렌더 창들의 seg_XX.mp4 (또는 /home/user/main10/<i>/frames) -> clip/segs/<i> (+bake 다시 계산)
# -> 효과음 믹스 + 색보정 -> overlay.py (1080x1920 업스케일 + 3편 스타일 아래 자막)
# usage: bash final.sh
set -e
E=/home/user/eng/bounce; C=$E/clips/origin_wand
RES=${RES:-"/mnt/project-files/10편_F급_지팡이가_태초의_지팡이였다/render2"}
for i in $(seq 0 45); do
  d=$C/segs/$i; rm -rf $d; mkdir -p $d/frames
  m="$RES/seg_$(printf %02d $i).mp4"
  if [ -f /home/user/main10/$i/frames/0001.png ] && [ ! -f "$m" ]; then
    cp /home/user/main10/$i/frames/*.png $d/frames/
  else
    ffmpeg -v error -i "$m" -start_number 1 $d/frames/%04d.png
  fi
  (cd $E && SEG=$i /tmp/bvenv/bin/python run.py clips/origin_wand/story.py --out $d --curves > $d/bake.log 2>&1)
  echo "seg $i $(ls $d/frames | wc -l) / $(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$d/bake.json'))['frames']))")"
done
cd $E && /tmp/bvenv/bin/python tools/story_render.py clips/origin_wand --only-post --grade ${GRADE:-none} 2>&1 | tail -3
cd /home/user/1/shorts10 && /tmp/bvenv/bin/python overlay.py $C /tmp/fonts /tmp/final10.mp4 ${JOBS:-4}
