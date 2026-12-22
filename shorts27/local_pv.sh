#!/bin/bash
# 이 창에서 미리보기 프레임(540x960 s8, 장면마다 2~3장)만 렌더. usage: bash local_pv.sh "<seg ...>" [jobs]  -> work/pv/<seg>/frames
PVD="/mnt/project-files/27편_재채기하면_1년이_지나가요/work/pv"; export PVD
one() {
  i=$1; cd /home/user/eng/bounce; O=/tmp/pv27/$i; rm -rf $O; mkdir -p $O $PVD/$i/frames
  SEG=$i /tmp/bvenv/bin/python run.py clips/achoo/story.py --out $O --curves > $O.log 2>&1
  n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$O/bake.json'))['frames']))")
  a=$(( n/4 > 0 ? n/4 : 1 )); st=$(( n/2 > 0 ? n/2 : 1 )); [ $n -gt 84 ] && { a=$(( n/6 )); st=$(( n/3 )); }
  FSTEP=$st SEG=$i /tmp/bvenv/bin/python run.py clips/achoo/story.py --out $O --res 540x960 --samples 8 --quality final --frames $a-$n --sheet-only >> $O.log 2>&1 || echo "FAIL $i"
  rm -f $PVD/$i/frames/*.png; cp $O/frames/*.png $PVD/$i/frames/; echo "pv $i n=$n $(ls $O/frames | wc -l) $(date +%H:%M:%S)"
}
export -f one
echo $1 | tr ' ' '\n' | xargs -P ${2:-3} -I{} bash -c 'one {}'; echo "PV ALL DONE"
