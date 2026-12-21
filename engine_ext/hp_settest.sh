#!/bin/bash
# 20편 세트 점검: 스틸 (본 렌더와 같은 색 보정, 720x1280) + 2초 움직임 렌더 (48프레임 432x768, 카메라가 돌며 다가감, 5스터드 마네킹) + 깜빡임 지도 + 면 겹침 검사.
# usage: bash hp_settest.sh <engine_root> <outdir> [stills|motion|coplanar|all]
set -e
HERE=$(cd "$(dirname "$0")" && pwd)
ENG=$1; OUT=$2; MODE=${3:-all}
mkdir -p "$OUT"
st() {   # name set cam tgt look lens dummies
  blender -b --python "$HERE/set_motion.py" -- "$ENG" "$2" "$OUT/still_$1" "$3" "$3" "$4" "$4" 1 720x1280 16 "$5" "$6" "$7" > "$OUT/still_$1.log" 2>&1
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
   "1_교실_아침 hp_classroom 8,11,6.5 -1,-7,3.8 - 24 2,4.4;-2,-3.6" \
   "2_교실_쪽지시험 hp_classroom -9,10,7 3,-4,3 hp_class_noon 24 2,4.4" \
   "3_교실_회상_노을 hp_classroom 9,9,7 -6,-2,3 hp_class_eve 22 -6,4.4" \
   "4_지하 hp_basement 4,14,9 0,-7,5 - 24 0,8;-2,-2" \
   "5_지하_문열림 hp_basement -3,4,5 0,-14,4 hp_basement+door_open 26 0,-9" \
   "6_강당_낮 hp_hall 8,15,10 0,-12,6 - 22 0,-2;0,1.5" \
   "7_강당_푸른어둠 hp_hall -6,10,4 0,-12,9 hp_hall_dark 22 0,-2;0,1.5" \
   "8_강당_금빛 hp_hall 6,10,6 0,-12,6 hp_hall_bright 22 0,-2;0,1.5" \
   "9_운동장_노을 hp_field 6,22,5 0,-10,6 - 26 -2,4;0,4;2,4" \
   "10_운동장_반대쪽 hp_field -4,-12,6 2,14,3 - 26 -2,4;0,4;2,4" \
  | xargs -P 2 -L 1 bash -c 'st "$@"' _
fi
if [ "$MODE" = motion ] || [ "$MODE" = all ]; then
  printf '%s\n' \
   "교실 hp_classroom 9,10,6.5 4,7,4.5 -2,-6,3 -4,-8,4 - 24 2,4.4;-2,-3.6" \
   "지하 hp_basement 3,7,6 -2,3,4 0,-8,4 0,-12,4 - 24 0,-2;2,2" \
   "강당 hp_hall 10,14,8 4,8,5 0,-10,6 0,-14,5 - 22 0,-2;0,1.5" \
   "강당_어둠 hp_hall -6,10,4 -2,4,3 0,-10,8 0,-10,10 hp_hall_dark 22 0,-2;0,1.5" \
   "운동장 hp_field 10,20,6 4,14,4 0,-10,6 0,-20,8 - 26 -2,4;0,4;2,4" \
  | xargs -P 2 -L 1 bash -c 'mo "$@"' _
fi
if [ "$MODE" = coplanar ] || [ "$MODE" = all ]; then
  blender -b --python "$HERE/tw_coplanar_check.py" -- "$ENG" hp_classroom,hp_basement+door_open,hp_hall,hp_field 2>&1 | grep -A60 COPLANAR > "$OUT/면겹침_검사.txt" || true
fi
echo "settest done -> $OUT"
