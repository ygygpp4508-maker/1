#!/bin/bash
# 나온 렌더(seg_XX.mp4)를 clip/segs 로 풀고 bake 까지 미리 해 둠. 바뀐 mp4 만 다시 함. usage: bash collect.sh [장면 번호들]
export E=/home/user/eng/bounce RES="/mnt/project-files/32편_1분_뒤가_보이는_안경/render"
one() {
  i=$1; m="$RES/seg_$(printf %02d $i).mp4"; d=$E/clips/king_shift/segs/$i; [ -f "$m" ] || exit 0
  k="$(stat -c '%s %Y' "$m")"; [ "$(cat $d/.src 2>/dev/null)" = "$k" ] && exit 0
  rm -rf $d; mkdir -p $d/frames; ffmpeg -v error -i "$m" -start_number 1 $d/frames/%04d.png
  cd $E; SEG=$i /tmp/bvenv/bin/python run.py clips/king_shift/story.py --out $d --curves > $d/bake.log 2>&1
  a=$(ls $d/frames | wc -l); b=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$d/bake.json'))['frames']))")
  [ "$a" = "$b" ] && echo "$k" > $d/.src || echo "프레임 수 다름 $i $a/$b"
}
export -f one; echo ${@:-$(seq 0 70)} | tr ' ' '\n' | xargs -P 4 -I{} bash -c 'one {}'
echo "모음 $(ls $E/clips/king_shift/segs/*/.src | wc -l)/71"
