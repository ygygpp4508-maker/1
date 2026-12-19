#!/bin/bash
# 15편 렌더 창 작업: 미리보기 프레임(540x960 s8 final, 장면마다 몇 장) -> 본 렌더(720x1280 s8 final) 를 맡은 장면만.
# usage: bash shorts15/remote_job.sh "<seg seg ...>" [pv|main|both]
#   미리보기 -> /mnt/project-files/15편_NPC가_플레이어를_키우는_게임/work/pv/<seg>/frames/*.png
#   본 렌더  -> /mnt/project-files/15편_NPC가_플레이어를_키우는_게임/render/seg_XX.mp4 (720x1280, 24fps, x264 crf 10 yuv444p)
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd)
SEGS="$1"; MODE=${2:-both}
P15="/mnt/project-files/15편_NPC가_플레이어를_키우는_게임"
OUTD="$P15/render"; PVD="$P15/work/pv"
(apt-get update >/dev/null 2>&1; apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libgbm1 libvulkan1 mesa-vulkan-drivers ffmpeg >/dev/null 2>&1) || true
if [ ! -x /tmp/bvenv/bin/python ]; then
  python3.13 -m venv /tmp/bvenv
  /tmp/bvenv/bin/pip install -q bpy==5.3.1 numpy pillow soundfile opencv-python-headless
fi
/tmp/bvenv/bin/python -c "import cv2" 2>/dev/null || /tmp/bvenv/bin/pip install -q opencv-python-headless
cp "$REPO/engine_ext/env/blender_shim.py" /tmp/bvenv/
printf '#!/bin/sh\nexec /tmp/bvenv/bin/python /tmp/bvenv/blender_shim.py "$@"\n' > /usr/local/bin/blender; chmod +x /usr/local/bin/blender
PACK=$(cat "$REPO"/render_pack/15/eng.tgz.part* | md5sum | cut -c1-12)
if [ "$(cat /home/user/eng/.pack15 2>/dev/null)" != "$PACK" ]; then
  rm -rf /home/user/eng /tmp/main15 /tmp/pv15; mkdir -p /home/user; cat "$REPO"/render_pack/15/eng.tgz.part* | tar xz -C /home/user
  echo "$PACK" > /home/user/eng/.pack15
fi
mkdir -p /tmp/main15 /tmp/pv15 "$OUTD" "$PVD"
N=$(nproc); J=$(( N / 2 )); [ $J -lt 1 ] && J=1
pv_one() {
  i=$1; cd /home/user/eng/bounce; O=/tmp/pv15/$i; mkdir -p $O
  SEG=$i /tmp/bvenv/bin/python run.py clips/npc_raise/story.py --out $O --curves > $O.log 2>&1
  n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$O/bake.json'))['frames']))")
  a=$(( n/5 > 0 ? n/5 : 1 )); st=$(( n*3/10 > 0 ? n*3/10 : 1 ))
  FSTEP=$st SEG=$i /tmp/bvenv/bin/python run.py clips/npc_raise/story.py --out $O --res 540x960 --samples 8 --quality final --frames $a-$n --sheet-only >> $O.log 2>&1
  mkdir -p $PVD/$i/frames; cp $O/frames/*.png $PVD/$i/frames/
  echo "pv $i n=$n frames $(ls $O/frames | wc -l)"
}
main_one() {
  i=$1; cd /home/user/eng/bounce
  RESUME=1 CHUNK=12 SEG=$i /tmp/bvenv/bin/python run.py clips/npc_raise/story.py --out /tmp/main15/$i \
     --res 720x1280 --samples 8 --quality final --sheet-only > /tmp/main15/$i.log 2>&1
  ffmpeg -v error -y -framerate 24 -i /tmp/main15/$i/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p \
     /tmp/main15/seg_$(printf %02d $i).mp4
  cp /tmp/main15/seg_$(printf %02d $i).mp4 "$OUTD/"
  echo "main $i frames $(ls /tmp/main15/$i/frames | wc -l) -> $OUTD/seg_$(printf %02d $i).mp4"
}
export -f pv_one main_one; export OUTD PVD
if [ "$MODE" != "main" ]; then echo $SEGS | tr ' ' '\n' | xargs -P $J -I{} bash -c 'pv_one {}'; echo "PV DONE: $SEGS"; fi
if [ "$MODE" != "pv" ]; then echo $SEGS | tr ' ' '\n' | xargs -P $J -I{} bash -c 'main_one {}'; echo "MAIN DONE: $SEGS"; fi
