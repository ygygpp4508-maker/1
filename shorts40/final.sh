#!/bin/bash
# 40편 완성본 합치기: 렌더 창들의 seg_XX.mp4 (또는 /tmp/main40bb/<i>/frames) -> clip/segs/<i> (+bake 다시 계산)
# -> 효과음 믹스 + 색보정 -> overlay.py (1080x1920 업스케일 + 3편 스타일 아래 자막)
# usage: bash final.sh
set -e
E=/home/user/e40/eng/bounce; C=$E/clips/vault_thieves
RES=${RES:-"/mnt/project-files/40편_도둑_100명이_갇힌_금고/render"}
for i in ${SEGLIST:-$(seq 0 ${LAST:-96})}; do
  d=$C/segs/$i; rm -rf $d; mkdir -p $d/frames
  m="$RES/seg_$(printf %02d $i).mp4"; [ -s "$RES/fix/seg_$(printf %02d $i).mp4" ] && m="$RES/fix/seg_$(printf %02d $i).mp4"; [ -s "$RES/fix/n_$(printf %02d $i).mp4" ] && m="$RES/fix/n_$(printf %02d $i).mp4"
  if [ -f /tmp/main40bb/$i/frames/0001.png ] && [ ! -f "$m" ] && grep -q DONE$i /tmp/main40bb/$i.log; then
    cp /tmp/main40bb/$i/frames/*.png $d/frames/
  else
    ffmpeg -v error -i "$m" -start_number 1 $d/frames/%04d.png
  fi
  (cd $E && SEG=$i /tmp/bvenv/bin/python run.py clips/vault_thieves/story.py --out $d --curves > $d/bake.log 2>&1)
  echo "seg $i $(ls $d/frames | wc -l) / $(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$d/bake.json'))['frames']))")"
done
[ -n "$SEGONLY" ] && exit 0
cd $E && /tmp/bvenv/bin/python tools/story_render.py clips/vault_thieves --only-post --grade ${GRADE:-none} 2>&1 | tail -3
cd /home/user/r40/shorts40 && /tmp/bvenv/bin/python overlay.py $C /tmp/fonts/fonts /tmp/final40.mp4 ${JOBS:-4}
