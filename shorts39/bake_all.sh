#!/bin/bash
# 효과음 믹스용: 모든 장면의 움직임만 계산 -> clips/hundred_shields/segs/<i>/bake.json.  usage: bash bake_all.sh [jobs]
one() { i=$1; E=/home/user/e39/eng/bounce; d=$E/clips/hundred_shields/segs/$i; mkdir -p $d; cd $E
  SEG=$i /tmp/bvenv/bin/python run.py clips/hundred_shields/story.py --out $d --curves > $d/bake.log 2>&1 || echo "BAKE FAIL $i"; }
export -f one; seq 0 ${LAST:-105} | xargs -P ${1:-3} -I{} bash -c 'one {}'; echo "BAKE DONE"
