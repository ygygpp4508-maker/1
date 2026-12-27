#!/bin/bash
# 35편 완성본 합치기: 렌더 창들의 seg_XX.mp4 (또는 /tmp/main35b/<i>/frames) -> clip/segs/<i> (+bake 다시 계산)
# -> 효과음 믹스 + 색보정 -> overlay.py (1080x1920 업스케일 + 3편 스타일 아래 자막)
# usage: bash final.sh
set -e
E=/home/user/eng/bounce; C=$E/clips/robot_school
RES=${RES:-"/mnt/project-files/35편_인간은_나_하나뿐인_로봇_학교/render"}
one() {
  i=$1; d=$C/segs/$i; mkdir -p $d
  m="$RES/seg_$(printf %02d $i).mp4"; g="$RES/fix/seg_$(printf %02d $i).mp4"; [ -f "$g" ] && m="$g"      # 고친 장면이 있으면 그것을 씀
  if [ -f "$m" ] && [ "$(cat $d/.src 2>/dev/null)" != "$m $(stat -c %Y-%s "$m")" ]; then
    rm -rf $d/frames; mkdir -p $d/frames; ffmpeg -v error -i "$m" -start_number 1 $d/frames/%04d.png; echo "$m $(stat -c %Y-%s "$m")" > $d/.src
  fi
  if [ "$C/plan.json" -nt $d/bake.json ]; then (cd $E && SEG=$i /tmp/bvenv/bin/python run.py clips/robot_school/story.py --out $d --curves > $d/bake.log 2>&1); fi
  n=$(ls $d/frames 2>/dev/null | wc -l); k=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$d/bake.json'))['frames']))"); [ "$n" = "$k" ] || echo "seg $i $n / $k"
}
export -f one; export E C RES
echo ${SEGLIST:-$(seq 0 ${LAST:-89})} | tr ' ' '\n' | xargs -P 4 -I{} bash -c 'one {}'
[ -n "$SEGONLY" ] && exit 0
cd $E && /tmp/bvenv/bin/python tools/story_render.py clips/robot_school --only-post --grade ${GRADE:-none} 2>&1 | tail -3
cd /home/user/r35/shorts35b && /tmp/bvenv/bin/python overlay.py $C /tmp/fonts/fonts /tmp/final35b.mp4 ${JOBS:-4}
