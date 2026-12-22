#!/bin/bash
# 21편 세트 점검: 스틸 (본 렌더와 같은 색 보정, 720x1280) + 2초 움직임 렌더 (48프레임 432x768, 카메라가 돌며 다가감) + 깜빡임 지도 + 면 겹침 검사.
# usage: bash jb_settest.sh <engine_root> <outdir> [stills|motion|coplanar|all]
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
ENG=$1; OUT=$2; MODE=${3:-all}
mkdir -p "$OUT"
st() {   # name set cam tgt look lens dummies [frame]
  blender -b --python "$HERE/jb_set_motion.py" -- "$ENG" "$2" "$OUT/still_$1" "$3" "$3" "$4" "$4" 1 720x1280 16 "$5" "$6" "$7" "${8:-1}" > "$OUT/still_$1.log" 2>&1
  cp "$OUT/still_$1/0000.png" "$OUT/스틸_$1.png"
}
mo() {   # name set cam0 cam1 tgt0 tgt1 look lens dummies
  for try in 1 2 3 4 5 6 7 8; do     # Blender 가 긴 렌더 도중 가끔 죽음 -> 있는 프레임은 건너뛰고 이어서
    [ "$(ls "$OUT/motion_$1" 2>/dev/null | grep -c png)" -ge 48 ] && break
    blender -b --python "$HERE/jb_set_motion.py" -- "$ENG" "$2" "$OUT/motion_$1" "$3" "$4" "$5" "$6" 48 432x768 8 "$7" "$8" "$9" >> "$OUT/motion_$1.log" 2>&1 || true
  done
  ffmpeg -v error -y -framerate 24 -i "$OUT/motion_$1/%04d.png" -c:v libx264 -crf 16 -pix_fmt yuv420p "$OUT/움직임_$1.mp4"
  /tmp/bvenv/bin/python "$HERE/flicker_check.py" "$OUT/motion_$1" "$OUT/깜빡임_$1.jpg" > "$OUT/깜빡임_$1.txt" 2>&1
}
export -f st mo; export HERE ENG OUT
if [ "$MODE" = stills ] || [ "$MODE" = all ]; then
  printf '%s\n' \
   "01_광장_아침 jb_square 5,15,5 0,-14,11 jb_morning 22 0,-4;3,-5" \
   "02_광장_정오 jb_square -6,16,9 0,-16,12 jb_noon 21 0,-4;-3,-5;3,-5" \
   "03_광장_노을 jb_square 4,12,3.5 0,-24,17 jb_dusk 20 0,-6" \
   "04_광장_밤 jb_square -4,15,5 0,-16,12 jb_night+tower_open 21 0,-6;-3,-8" \
   "05_광장_자정축제 jb_square 5,14,6 0,-16,13 jb_midnight+bell_swing 21 0,-4;-3,-4;3,-4 34" \
   "06_광장_새벽 jb_square 8,14,6 -2,-14,10 jb_dawn 21 0,-4;-3,-4" \
   "07_빵집 jb_square -6,2,5 -18,-9,5 jb_morning 22 -12,-10" \
   "08_대장간 jb_square 6,2,5 18,-9,5 jb_dusk 22 12,-10" \
   "09_광장_반대쪽 jb_square 1,-16,5 -2,24,5 jb_morning 20 0,0;-3,-1" \
   "10_탑안_노을 jb_tower_in 4,9,8 0,-8,14.5 jb_tower_dim+gear_broken 18 0,-6.3,10;-3,2" \
   "11_탑안_등불 jb_tower_in -5,9,9 1,-8,14 jb_tower_lit+gears_turn 18 2.5,-6.3,10;-1,2 30" \
   "12_탑안_먼지 jb_tower_in 1,2,16 4,-8.5,17.5 jb_tower_lit+gear_dust+gear_fixed+high_step 20 2.4,-6.5,13.2" \
   "13_알현실 jb_throne 4,8.5,6 0,-13,5 jb_morning 22 2.5,-6" \
   "14_알현실_노을 jb_throne -4,6,6 1,-13,5 jb_dusk 20 1.5,-6" \
  | xargs -P 4 -L 1 bash -c 'st "$@"' _
fi
if [ "$MODE" = motion ] || [ "$MODE" = all ]; then
  printf '%s\n' \
   "광장_아침 jb_square 9,15,6 3,8,4 0,-14,9 0,-20,13 jb_morning+clock_run+bell_swing 22 0,-4;3,-5" \
   "광장_밤 jb_square -8,14,5 -3,8,6 0,-16,9 0,-22,18 jb_night+clock_stop_24 22 0,-6;-3,-8" \
   "광장_빵집 jb_square -2,6,6 -8,-1,5 -18,-9,5 -18,-9,5.5 jb_dusk 22 -11,-11" \
   "탑안_등불 jb_tower_in 6,8,7 2,4,12 0,-8,12 2,-8,16 jb_tower_lit+gears_turn 18 0,-6.3,10;-3,2" \
   "탑안_노을 jb_tower_in -5,8,14 1,3,16 1,-8,14 4,-8,18 jb_tower_dim+gear_broken+gear_dust+gears_start_20 18 -2,-6.3,10" \
   "알현실 jb_throne 7,8,7 2,2,5 0,-12,5 0,-14,5 jb_morning 22 -2,-6" \
  | xargs -P 4 -L 1 bash -c 'mo "$@"' _
fi
if [ "$MODE" = coplanar ] || [ "$MODE" = all ]; then
  for s in jb_square+tower_open jb_tower_in+high_step+gear_fixed+gear_dust jb_throne; do
    (NREP=400 blender -b --python "$HERE/tw_coplanar_check.py" -- "$ENG" $s 2>&1 | sed -n '/COPLANAR/,$p' > "$OUT/cop_${s%%+*}.txt") &
  done; wait
  cat "$OUT"/cop_*.txt > "$OUT/면겹침_검사.txt"
fi
echo "settest done -> $OUT"
