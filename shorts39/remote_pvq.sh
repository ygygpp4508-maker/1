#!/bin/bash
# 39편 미리보기 줄서기: 남은 장면을 하나씩 집어 세 장씩(540x960) 그림.  usage: bash shorts39/remote_pvq.sh [동시에 몇 장면, 기본 2]
#   결과: work/pv/<장면>/frames/*.png   자리 맡기: work/pv_claim/<장면>
REPO=$(cd "$(dirname "$0")/.." && pwd)
export MESA_SHADER_CACHE_DIR=${MESA_SHADER_CACHE_DIR:-/tmp/mesa_new}
export P="/mnt/project-files/39편_방패만_100개_든_기사"; export BASEDIR=${BASEDIR:-/home/user/e39}; export B=$BASEDIR
bash "$REPO/shorts39/remote_job.sh" "" setup || { echo "SETUP FAIL"; exit 1; }
mkdir -p "$P/work/pv" "$P/work/pv_claim"; ORDER="${ORDER:-$(seq 0 105)}"; export ORDER
worker() {
  for i in $ORDER; do
    mkdir "$P/work/pv_claim/$i" 2>/dev/null || continue
    cd $B/eng/bounce; O=/tmp/pv39r/$i; ok=
    for try in 1 2; do
      rm -rf $O; mkdir -p $O
      SEG=$i /tmp/bvenv/bin/python run.py clips/hundred_shields/story.py --out $O --curves > $O.log 2>&1 || continue
      n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$O/bake.json'))['frames']))")
      a=$(( n/5 > 0 ? n/5 : 1 )); st=$(( n*2/5 > 0 ? n*2/5 : 1 ))
      FSTEP=$st SEG=$i /tmp/bvenv/bin/python run.py clips/hundred_shields/story.py --out $O --res 540x960 --samples 8 --quality final --frames $a-$n --sheet-only >> $O.log 2>&1
      [ $(ls $O/frames/*.png 2>/dev/null | wc -l) -ge 2 ] && { ok=1; break; }
    done
    if [ -n "$ok" ]; then mkdir -p "$P/work/pv/$i/frames"; cp $O/frames/*.png "$P/work/pv/$i/frames/"; echo "pv $i"
    else rmdir "$P/work/pv_claim/$i"; echo "FAIL $i"; tail -3 $O.log; fi
  done
}
export -f worker
for w in $(seq ${1:-2}); do worker & sleep 4; done; wait; echo "PVQ DONE"
