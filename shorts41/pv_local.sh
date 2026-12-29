#!/bin/bash
# 미리보기용: 장면마다 한 장 (60%, 긴 장면은 20%도) 540x960 최종 품질 -> /tmp/pvm/<seg>/frames.  usage: bash pv_local.sh "<seg ...>" [jobs]
one() {
  i=$1; [ -n "$(ls /tmp/pvm/$i/frames/*.png 2>/dev/null)" ] && return; cd /home/user/e41/eng/bounce; O=/tmp/pvm/$i; rm -rf $O; mkdir -p $O
  SEG=$i /tmp/bvenv/bin/python run.py clips/client_culprit/story.py --out $O --curves > $O.log 2>&1 || { echo "BAKE FAIL $i"; return; }
  n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$O/bake.json'))['frames']))")
  a=$(( n*6/10 + 1 )); st=1; [ $n -ge 85 ] && { a=$(( n/5 )); st=$(( n*4/10 )); }; b=$(( n*6/10 + 1 ))
  FSTEP=$st SEG=$i /tmp/bvenv/bin/python run.py clips/client_culprit/story.py --out $O --res 540x960 --samples 8 --quality final --frames $a-$b --sheet-only >> $O.log 2>&1 || echo "RENDER FAIL $i"
  echo "pv $i n=$n $(ls $O/frames | wc -l)"
}
export -f one
echo $1 | tr ' ' '\n' | xargs -P ${2:-2} -I{} bash -c 'one {}'
