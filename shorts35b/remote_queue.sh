#!/bin/bash
# 35편 본 렌더 줄서기: 여러 창이 같은 목록에서 빈 장면을 하나씩 집어 렌더 (폴더 만들기로 자리 맡기). 다시 돌려도 됨.
# usage: BASEDIR=/home/user/ep35 bash shorts35b/remote_queue.sh <창 이름>
set -e
W=${1:-window}; REPO=$(cd "$(dirname "$0")/.." && pwd)
P="/mnt/project-files/35편_인간은_나_하나뿐인_로봇_학교"; Q="$P/render/queue"; B=${BASEDIR:-/home/user}; export W P Q B
bash "$REPO/shorts35b/remote_job.sh" "" main                 # 엔진 준비만
export VER=$(cat "$REPO/shorts35b/VERSION")               # 수정본 번호: fix.txt 의 "번호:장면" 가운데 이 번호 이하만 집음
worker() {
  cd $B/eng/bounce
  while true; do
    i=""
    for s in $(cat "$Q/fix.txt" 2>/dev/null) $(cat "$Q/list.txt"); do
      [ -d "$Q/claim/$s" ] && continue
      case $s in *:*) [ "${s%%:*}" -le "$VER" ] || continue;; esac
      if mkdir "$Q/claim/$s" 2>/dev/null; then echo "$W $(date -u +%H:%M)" > "$Q/claim/$s/who"; c=$s; i=${s#*:}; break; fi
    done
    [ -z "$i" ] && break
    o=/tmp/main35b/$i; rm -rf $o $o.log; mkdir -p $o
    n=0; for t in 1 2 3 4 5 6; do
      RESUME=1 CHUNK=8 SEG=$i /tmp/bvenv/bin/python run.py clips/robot_school/story.py --out $o --res 720x1280 --samples 8 --quality final --sheet-only > $o.log 2>&1 || true
      n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$o/bake.json'))['frames']))" 2>/dev/null || echo 0)
      [ "$n" -gt 0 ] && [ "$(ls $o/frames | wc -l)" = "$n" ] && break
    done
    m=$(ls $o/frames 2>/dev/null | wc -l)
    if [ "$n" -gt 0 ] && [ "$m" = "$n" ]; then
      f=seg_$(printf %02d $i).mp4
      ffmpeg -v error -y -framerate 24 -i $o/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p /tmp/main35b/$f
      D="$P/render"; case $c in *:*) D="$P/render/fix"; mkdir -p "$D";; esac; cp /tmp/main35b/$f "$D/$f"; echo "$W $n $1 $(date -u +%H:%M)" > "$Q/claim/$c/done"; echo "OK $i $n"
    else echo "$W $m/$n $(tail -1 $o.log)" > "$Q/claim/$c/fail"; echo "FAIL $i $m/$n"; fi
  done
}
export -f worker
J=$(( $(nproc) / 2 )); [ $J -lt 1 ] && J=1
for k in $(seq $J); do worker & done; wait
echo "QUEUE DONE $W"
