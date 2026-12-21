#!/bin/bash
# 19편 세트 점검: 스틸 (본 렌더와 같은 색 보정, 720x1280) + 2초 움직임 렌더 (48프레임 432x768, 카메라가 돌며 다가감, 5스터드 마네킹) + 깜빡임 지도 + 면 겹침 검사.
# usage: bash tw_settest.sh <engine_root> <outdir> [stills|motion|coplanar|all]
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
ENG=$1; OUT=$2; MODE=${3:-all}
mkdir -p "$OUT"
st() {   # name set cam tgt look lens
  blender -b --python "$HERE/set_motion.py" -- "$ENG" "$2" "$OUT/still_$1" "$3" "$3" "$4" "$4" 1 720x1280 16 "$5" "$6" > "$OUT/still_$1.log" 2>&1
  cp "$OUT/still_$1/0000.png" "$OUT/스틸_$1.png"
}
mo() {   # name set cam0 cam1 tgt0 tgt1 look lens dummies
  for try in 1 2 3 4 5 6 7 8; do     # Blender 가 긴 렌더 도중 가끔 죽음 -> 있는 프레임은 건너뛰고 이어서
    [ "$(ls "$OUT/motion_$1" 2>/dev/null | grep -c png)" -ge 48 ] && break
    blender -b --python "$HERE/set_motion.py" -- "$ENG" "$2" "$OUT/motion_$1" "$3" "$4" "$5" "$6" 48 432x768 8 "$7" "$8" "$9" >> "$OUT/motion_$1.log" 2>&1 || true
  done
  ffmpeg -v error -y -framerate 24 -i "$OUT/motion_$1/%04d.png" -c:v libx264 -crf 16 -pix_fmt yuv420p "$OUT/움직임_$1.mp4"
  /tmp/bvenv/bin/python "$HERE/flicker_check.py" "$OUT/motion_$1" "$OUT/깜빡임_$1.jpg" > "$OUT/깜빡임_$1.txt" 2>&1
}
export -f st mo; export HERE ENG OUT
if [ "$MODE" = stills ] || [ "$MODE" = all ]; then
  printf '%s\n' \
   "1_광장 tw_plaza 7,30,6 -1,-4,8 - 26" \
   "2_복도_횃불 tw_hall 2.5,16,6 0,-12,3.5 - 26" \
   "3_복도_이끼 tw_hall 1.5,9,5 0,-18,4 tw_moss 26" \
   "4_보스홀 tw_boss 4,16,9 0,-6,4 - 24" \
   "5_꼭대기 tw_top 9,14,8 0,-9,8 - 26" \
   "6_수정방 tw_heart 3,11,6 0,-4,4 - 24" \
   "7_광장_새벽_문열림 tw_plaza -6,22,4 0,-14,6 tw_victory+gate_open 28" \
   "8_꼭대기_노을쪽 tw_top 0,-4,6 0,30,3 - 24" \
  | xargs -P 2 -L 1 bash -c 'st "$@"' _
fi
if [ "$MODE" = motion ] || [ "$MODE" = all ]; then
  printf '%s\n' \
   "광장 tw_plaza 14,30,7 4,18,5 0,-6,8 -1,-10,6 - 28 -5,2;3,6" \
   "복도 tw_hall -3,17,6 2,13,4.5 0,-8,3 0,-14,4 - 26 0,8;0,-2" \
   "이끼 tw_hall 3,15,5 -2,10.5,4 0,-10,3 0,-18,4 tw_moss 26 0,4" \
   "보스홀 tw_boss 10,18,8 3,12,5 0,-6,5 0,-6,4 - 24 0,10;7,-1" \
   "꼭대기 tw_top -8,16,7 -3,9,4 0,-8,7 0,-12,9 - 26 0,10" \
   "수정방 tw_heart 6,12,5 1,8,3 0,-4,4 0,-4,5 - 24 0,7" \
  | xargs -P 2 -L 1 bash -c 'mo "$@"' _
fi
if [ "$MODE" = coplanar ] || [ "$MODE" = all ]; then
  blender -b --python "$HERE/gr_set_coplanar_check.py" -- "$ENG" tw_plaza,tw_hall,tw_boss,tw_top,tw_heart 2>&1 | grep -A12 COPLANAR > "$OUT/면겹침_검사.txt" || true
fi
echo "settest done -> $OUT"
