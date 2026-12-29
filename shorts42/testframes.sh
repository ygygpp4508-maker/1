#!/bin/bash
# 시험 프레임: 장면마다 bake 후 3장(20%, 55%, 90%) 저해상도 렌더 -> /tmp/tf42/<seg>/frames
# usage: bash testframes.sh "<seg ...>" [jobs]
SEGS="$1"; J=${2:-2}
one() {
  i=$1; cd /home/user/e42/eng/bounce; O=/tmp/tf42/$i; rm -rf $O; mkdir -p $O
  SEG=$i /tmp/bvenv/bin/python run.py clips/zero_score/story.py --out $O --curves > $O.log 2>&1 || { echo "BAKE FAIL $i"; tail -5 $O.log; return; }
  n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$O/bake.json'))['frames']))")
  a=$(( n/5 > 0 ? n/5 : 1 )); st=${ONE:+$n}; st=${st:-$(( n*7/20 > 0 ? n*7/20 : 1 ))}; [ -n "$ONE" ] && a=$(( n*3/5 > 0 ? n*3/5 : 1 ))
  FSTEP=$st SEG=$i /tmp/bvenv/bin/python run.py clips/zero_score/story.py --out $O --res 360x640 --samples 4 --quality final --frames $a-$n --sheet-only >> $O.log 2>&1 || { echo "RENDER FAIL $i"; tail -5 $O.log; }
  echo "seg $i n=$n $(ls $O/frames 2>/dev/null | wc -l)"
}
export -f one
echo $SEGS | tr ' ' '\n' | xargs -P $J -I{} bash -c 'one {}'
