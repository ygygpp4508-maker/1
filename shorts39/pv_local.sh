#!/bin/bash
# 100프레임 미리보기용: 장면마다 두 장 (30%, 75%) 540x960 최종 품질 -> /tmp/pvb/<seg>/frames.  usage: bash pv_local.sh "<seg ...>" [jobs]
one() {
  i=$1; cd /home/user/e39/eng/bounce; O=/tmp/pvb/$i; rm -rf $O; mkdir -p $O
  SEG=$i /tmp/bvenv/bin/python run.py clips/hundred_shields/story.py --out $O --curves > $O.log 2>&1 || { echo "BAKE FAIL $i"; return; }
  n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$O/bake.json'))['frames']))")
  FSTEP=$(( n*9/20 )) SEG=$i /tmp/bvenv/bin/python run.py clips/hundred_shields/story.py --out $O --res 540x960 --samples 8 --quality final --frames $(( n*3/10 + 1 ))-$(( n*4/5 )) --sheet-only >> $O.log 2>&1 || echo "RENDER FAIL $i"
  echo "pv $i n=$n $(ls $O/frames | wc -l)"
}
export -f one
echo $1 | tr ' ' '\n' | xargs -P ${2:-2} -I{} bash -c 'one {}'
