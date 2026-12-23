#!/bin/bash
# 30편 마감 손보기: 붕붕이 꼬리 끝(tail)과 지붕 창 테두리(ring) 둘레만 다시 그림 (화면 전체가 아니라 작은 상자)
# usage: bash shorts30/fix_job.sh "<seg:mode ...>" [동시 개수]     예) "55:ring,tail 28:tail"
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd); J=${2:-2}
if [ -z "$LOCAL" ]; then rm -f /home/user/eng/.pack30; bash "$REPO/shorts30/remote_job.sh" "" main; cp "$REPO"/shorts30/fix_engine/{blender_render,ud_bung}.py /home/user/eng/bounce/render/; cp "$REPO"/shorts30/fix_engine/ud_yard.py /home/user/eng/bounce/render/setlib/; fi
export OUT="/mnt/project-files/30편_드래곤을_중고로_샀어요/work/fix"; mkdir -p "$OUT" /tmp/fix30
part() {      # seg mode a b
  O=/tmp/fix30/$1_$3; mkdir -p $O; cd /home/user/eng/bounce
  for t in 1 2 3 4 5 6 7 8; do
    FIXBOX=$2 SEG=$1 /tmp/bvenv/bin/python run.py clips/used_dragon/story.py --out $O --res 720x1280 --samples 8 --quality final --sheet-only --frames $3-$4 > $O.log 2>&1 || true
    k=$(echo $2 | tr ',' '\n' | wc -l); [ $(ls $O/frames/*.json 2>/dev/null | wc -l) -ge $(( ($4 - $3 + 1) * k )) ] && break
  done
  mkdir -p "$OUT/$1"; cp $O/frames/*.png $O/frames/*.json "$OUT/$1/"; echo "seg $1 $3-$4 json $(ls $O/frames/*.json | wc -l)"
}
export -f part
for x in $1; do
  i=${x%%:*}; m=${x#*:}
  n=$(/tmp/bvenv/bin/python - $i "$REPO" <<'P'
import sys
print(dict(zip([1,9,10,11,12,13,14,15,16,17,18,28,29,31,34,35,36,38,39,48,49,50,52,53,54,55],[40,106,53,94,53,67,64,25,90,54,64,65,124,77,81,66,56,59,60,71,109,96,94,100,101,148]))[int(sys.argv[1])])
P
)
  a=1; while [ $a -le $n ]; do b=$((a + 26)); [ $b -gt $n ] && b=$n; echo "$i $m $a $b"; a=$((b + 1)); done
done | xargs -P $J -L1 bash -c 'part $0 $1 $2 $3'
echo "FIX DONE: $1"
