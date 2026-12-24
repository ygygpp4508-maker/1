#!/bin/bash
# 31편 완성본 합치기: 렌더 창들의 seg_XX.mp4 (또는 /tmp/main31/<i>/frames) -> clip/segs/<i> (+bake 다시 계산)
# -> 효과음 믹스 + 색보정 -> overlay.py (1080x1920 업스케일 + 3편 스타일 아래 자막)
# usage: bash final.sh
set -e
E=/home/user/eng/bounce; C=$E/clips/king_shift
RES=${RES:-"/mnt/project-files/31편_무덤에서_깨어난_왕의_첫_출근/render"}
for i in ${SEGLIST:-$(seq 0 73)}; do
  d=$C/segs/$i; rm -rf $d; mkdir -p $d/frames
  m="$RES/seg_$(printf %02d $i).mp4"
  if [ -f /tmp/main31/$i/frames/0001.png ] && [ ! -f "$m" ] && grep -q DONE$i /tmp/main31/$i.log; then
    cp /tmp/main31/$i/frames/*.png $d/frames/
  else
    ffmpeg -v error -i "$m" -start_number 1 $d/frames/%04d.png
  fi
  (cd $E && SEG=$i /tmp/bvenv/bin/python run.py clips/king_shift/story.py --out $d --curves > $d/bake.log 2>&1)
  echo "seg $i $(ls $d/frames | wc -l) / $(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$d/bake.json'))['frames']))")"
done
[ -n "$SEGONLY" ] && exit 0
cd $E && /tmp/bvenv/bin/python tools/story_render.py clips/king_shift --only-post --grade ${GRADE:-none} 2>&1 | tail -3
cd /home/user/1/shorts31 && /tmp/bvenv/bin/python overlay.py $C /tmp/fonts/fonts /tmp/final31.mp4 ${JOBS:-4}
