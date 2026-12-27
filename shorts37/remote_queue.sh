#!/bin/bash
# 36편 본 렌더 줄서기: 남은 장면을 앞에서부터 하나씩 집어 렌더 (다른 창과 겹치지 않게 render/claim/<장면>.<표식> 폴더로 자리 맡기).
# usage: bash shorts36/remote_queue.sh [동시에 몇 장면, 기본 2]
#   먼저 fix.txt (다시 그릴 장면) -> 그다음 0~88.  결과: render/seg_XX.mp4 (fix 는 render/fix/seg_XX.mp4)
REPO=$(cd "$(dirname "$0")/.." && pwd); export REPO
export MESA_SHADER_CACHE_DIR=${MESA_SHADER_CACHE_DIR:-/tmp/mesa_new}
export P="/mnt/project-files/36편_밤마다_한_명이_가짜로_바뀌는_대피소" ; export BASEDIR=${BASEDIR:-/home/user/ep36}
export B=$BASEDIR
bash "$REPO/shorts36/remote_job.sh" "" setup || { echo "SETUP FAIL"; exit 1; }
mkdir -p "$P/render/claim" "$P/render/fix" /tmp/main36
ORDER="${ORDER:-$(cat "$P/render/order.txt" 2>/dev/null)}"; ORDER="${ORDER:-$(seq 0 88)}"; export ORDER
STAMP=$(cat "$P/render/stamp.txt" 2>/dev/null || echo 0); export STAMP
worker() {
  for i in $(for s in $(cat "$P/render/fix.txt" 2>/dev/null); do case $s in n*) echo "$s";; *) echo "f$s";; esac; done) $ORDER; do
    k=${i#[fn]}; s=$(printf %02d $k); D="$P/render"; N=seg; [ "$k" != "$i" ] && D="$P/render/fix"; [ "${i#n}" != "$i" ] && N=n
    [ -s "$D/${N}_$s.mp4" ] && continue
    mkdir "$P/render/claim/$i.$STAMP" 2>/dev/null || continue
    cd $B/eng/bounce; rm -rf /tmp/main36/$i; ok=
    for try in 1 2 3; do
      RESUME=1 CHUNK=12 SEG=$k /tmp/bvenv/bin/python run.py clips/one_fake/story.py --out /tmp/main36/$i --res 720x1280 --samples 8 --quality final --sheet-only >> /tmp/main36_$i.log 2>&1
      n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('/tmp/main36/$i/bake.json'))['frames']))"); g=$(ls /tmp/main36/$i/frames/*.png 2>/dev/null | wc -l)
      [ "$n" = "$g" ] && { ok=1; break; }
    done
    if [ -n "$ok" ]; then
      ffmpeg -v error -y -framerate 24 -i /tmp/main36/$i/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p /tmp/main36/seg_$i.mp4 && cp /tmp/main36/seg_$i.mp4 "$D/${N}_$s.tmp" && mv "$D/${N}_$s.tmp" "$D/${N}_$s.mp4" && echo "main $i $n 장"
      rm -rf /tmp/main36/$i
    else rmdir "$P/render/claim/$i.$STAMP"; echo "FAIL $i ($g/$n)"; tail -3 /tmp/main36_$i.log; fi
  done
}
export -f worker
for w in $(seq ${1:-2}); do worker & sleep 4; done; wait; echo "QUEUE DONE"
