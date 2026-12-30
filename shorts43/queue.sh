#!/bin/bash
# 43편 줄서기 (시험 그림, 미리보기, 본 렌더). 40편이나 39편 엔진 위에 43편 묶음만 덮어써서 씀 (깃 필요 없음).
# usage: bash "/mnt/project-files/43편_레벨_1만_뽑는_길드/work/렌더팩/queue.sh" <pv|main> [동시에 몇 장면, 기본 2]
MODE=$1; J=${2:-2}
sysctl -w vm.max_map_count=1048576 >/dev/null 2>&1      # 메모리 구역 한도 (모자라면 블렌더가 꺼짐)
[ "$(cat /proc/sys/vm/max_map_count)" -gt 500000 ] && export STEP=${STEP:-30} || export STEP=${STEP:-6}
export P="/mnt/project-files/43편_레벨_1만_뽑는_길드" MODE
export MESA_SHADER_CACHE_DIR=${MESA_SHADER_CACHE_DIR:-/tmp/mesa_4300}
for d in $BASEDIR /home/user/e43 /home/user/e42 /home/user/e41 /home/user/e40 /home/user/e39; do [ -f $d/eng/bounce/run.py ] && { B=$d; break; }; done
[ -z "$B" ] && { echo "엔진 없음: 40편 엔진이 있는 창에서 돌려 주세요"; exit 1; }
export B; K="$P/work/렌더팩"; V=$(cat "$K/ver.txt"); export V
K1=$(ls -d /mnt/project-files/41편*/work/렌더팩 | head -1)
if [ ! -f $B/eng/.pack40 ] && [ ! -d $B/eng/bounce/clips/vault_thieves ]; then for p in "$K1"/40/*.tgz; do tar xzf "$p" -C $B || exit 1; done; echo sh > $B/eng/.pack40; fi
if [ "$(cat $B/eng/.yrver 2>/dev/null)" != "$(cat "$K1/ver.txt")" ]; then for p in "$K1"/patch*.tgz; do tar xzf "$p" -C $B || exit 1; done; cat "$K1/ver.txt" > $B/eng/.yrver; fi
K2=$(ls -d /mnt/project-files/42편*/work/렌더팩 | head -1)
if [ "$(cat $B/eng/.ztver 2>/dev/null)" != "$(cat "$K2/ver.txt")" ]; then for p in "$K2"/patch*.tgz; do tar xzf "$p" -C $B || exit 1; done; cat "$K2/ver.txt" > $B/eng/.ztver; rm -f $B/eng/.lgver $B/eng/.lg_*; fi
if [ "$(cat $B/eng/.lgver 2>/dev/null)" != "$V" ]; then
  for p in "$K"/patch*.tgz; do m=$B/eng/.lg_$(basename "$p"); s=$(md5sum < "$p"); [ "$(cat $m 2>/dev/null)" = "$s" ] && continue
    cp "$p" /tmp/_lg.tgz && tar xzf /tmp/_lg.tgz -C $B || { echo "PATCH FAIL"; exit 1; }; echo "$s" > $m; done; echo "$V" > $B/eng/.lgver; rm -rf /tmp/q43
fi
mkdir -p /tmp/q43 "$P/render/claim" "$P/render/fix" "$P/work/pv_claim"
echo "엔진 $B 판 $V"
render() {   # render <장면> <출력 폴더> <pv|main>
  local i=$1 O=$2 r=$4 n a st; cd $B/eng/bounce
  if [ $3 = pv ]; then
    SEG=$i /tmp/bvenv/bin/python run.py clips/lv1_guild/story.py --out $O --curves > $O.log 2>&1 || return 1
    n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$O/bake.json'))['frames']))")
    a=$(( n/5 > 0 ? n/5 : 1 )); st=$(( n*7/20 > 0 ? n*7/20 : 1 ))
    FSTEP=$st SEG=$i /tmp/bvenv/bin/python run.py clips/lv1_guild/story.py --out $O --res 540x960 --samples 8 --quality final --frames $a-$n --sheet-only >> $O.log 2>&1
    [ $(ls $O/frames/*.png 2>/dev/null | wc -l) -ge 2 ]
  else
    if [ -n "$r" ]; then local x y z=${r#*-}; mkdir -p $O/frames      # 조각: 10장씩 새로 띄우고, 있는 장은 건너뜀 (한 번에 다 그리면 메모리 오류)
      for x in $(seq ${r%-*} $STEP $z); do y=$((x+STEP-1)); [ $y -gt $z ] && y=$z
        while [ $x -le $y ] && [ -s $O/frames/$(printf %04d $x).png ]; do x=$((x+1)); done; [ $x -gt $y ] && continue
        RESUME=1 SEG=$i /tmp/bvenv/bin/python run.py clips/lv1_guild/story.py --out $O --res 720x1280 --samples 8 --quality final --frames $x-$y --sheet-only >> $O.log 2>&1
      done; [ $(ls $O/frames/*.png 2>/dev/null | wc -l) = $(( z - ${r%-*} + 1 )) ]; return; fi
    RESUME=1 CHUNK=$STEP SEG=$i /tmp/bvenv/bin/python run.py clips/lv1_guild/story.py --out $O --res 720x1280 --samples 8 --quality final --sheet-only >> $O.log 2>&1
    n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$O/bake.json'))['frames']))"); [ "$n" = "$(ls $O/frames/*.png 2>/dev/null | wc -l)" ]
  fi
}
worker() {
  while :; do got=
    [ "$(cat "$P/work/렌더팩/ver.txt")" != "$V" ] && { echo "묶음이 새 판으로 바뀜: 같은 명령을 다시 돌려 주세요"; return; }
    for i in $(cat "$P/work/렌더팩/order_$MODE.txt"); do      # 장면번호.판번호
      s=${i%.*}; r=; case $s in *_*) r=${s#*_}; s=${s%_*};; esac; C="$P/work/pv_claim/$MODE.$i"; mkdir "$C" 2>/dev/null || continue
      got=1; O=/tmp/q43/$MODE.$i; ok=
      for try in 1 2; do [ $MODE = pv ] && rm -rf $O; mkdir -p $O; render $s $O $MODE $r && { ok=1; break; }; done
      if [ -z "$ok" ]; then rmdir "$C"; echo "FAIL $i"; tail -4 $O.log | cut -c1-300; sleep 5; continue; fi
      if [ $MODE = pv ]; then mkdir -p "$P/work/pv/$s"; rm -f "$P/work/pv/$s"/*.png; for f in $O/frames/*.png; do cp $f "$P/work/pv/$s/"; done
      else r1=${r%-*}; ss=$(printf %02d $s); ffmpeg -v error -y -framerate 24 -start_number ${r1:-1} -i $O/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p $O.mp4 && D="$P/render"; [ ${i#*.} != 1 ] && D="$P/render/fix"; [ -n "$r" ] && { ss=${ss}_$r; mkdir -p "$P/render/part"; D="$P/render/part"; }; cp $O.mp4 "$D/$ss.tmp$$" && mv "$D/$ss.tmp$$" "$D/seg_$ss.mp4"; fi
      rm -rf $O; echo "$MODE $i 끝 $(TZ=Asia/Seoul date +%H:%M)"; break
    done
    [ -z "$got" ] && return
  done
}
export -f worker render
for w in $(seq $J); do worker & sleep 3; done; wait
[ "$(cat "$P/work/렌더팩/ver.txt")" != "$V" ] && { echo "새 판으로 이어서 돌림"; sleep $((RANDOM%5+3)); exec bash "$P/work/렌더팩/queue.sh" $MODE $J; }
echo "QUEUE DONE"
