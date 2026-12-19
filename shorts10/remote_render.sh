#!/bin/bash
# 10편 본 렌더를 렌더 전용 창(다른 클라우드 컨테이너)에서 나눠 돌리기. 엔진+에셋 묶음: render_pack/10/eng.tgz
# usage: bash shorts10/remote_render.sh "<seg seg ...>"
#   -> /mnt/project-files/10편_F급_지팡이가_태초의_지팡이였다/render/seg_XX.mp4 (720x1280, 24fps, x264 crf 10 yuv444p)
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd)
SEGS="$1"
OUTD="/mnt/project-files/10편_F급_지팡이가_태초의_지팡이였다/render2"
# 1) Blender(bpy) + 소프트웨어 OpenGL
(apt-get update >/dev/null 2>&1; apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libgbm1 libvulkan1 mesa-vulkan-drivers ffmpeg >/dev/null 2>&1) || true
if [ ! -x /tmp/bvenv/bin/python ]; then
  python3.13 -m venv /tmp/bvenv
  /tmp/bvenv/bin/pip install -q bpy==5.3.1 numpy pillow soundfile opencv-python-headless
fi
/tmp/bvenv/bin/python -c "import cv2" 2>/dev/null || /tmp/bvenv/bin/pip install -q opencv-python-headless
cp "$REPO/engine_ext/env/blender_shim.py" /tmp/bvenv/
printf '#!/bin/sh\nexec /tmp/bvenv/bin/python /tmp/bvenv/blender_shim.py "$@"\n' > /usr/local/bin/blender; chmod +x /usr/local/bin/blender
# 2) 엔진 + 10편 에셋 + 폰트
mkdir -p /home/user
if [ ! -f /home/user/eng/.pack_v2 ]; then rm -rf /home/user/eng /tmp/main10; cat "$REPO"/render_pack/10/eng.tgz.part* | tar xz -C /home/user; fi
[ -d /tmp/fonts ] || tar xzf "$REPO/render_pack/10/fonts.tgz" -C /tmp
mkdir -p /home/user/eng/bounce/clips/origin_wand/audio
# 3) 렌더 (코어 2개당 1줄)
N=$(nproc); J=$(( N / 2 )); [ $J -lt 1 ] && J=1
mkdir -p /tmp/main10 "$OUTD"
render_one() {
  i=$1
  cd /home/user/eng/bounce
  RESUME=1 CHUNK=12 SEG=$i /tmp/bvenv/bin/python run.py clips/origin_wand/story.py --out /tmp/main10/$i \
     --res 720x1280 --samples 8 --quality final --sheet-only > /tmp/main10/$i.log 2>&1
  ffmpeg -v error -y -framerate 24 -i /tmp/main10/$i/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p \
     /tmp/main10/seg_$(printf %02d $i).mp4
  cp /tmp/main10/seg_$(printf %02d $i).mp4 "$OUTD/"
  echo "seg $i frames $(ls /tmp/main10/$i/frames | wc -l) -> $OUTD/seg_$(printf %02d $i).mp4"
}
export -f render_one; export OUTD
echo $SEGS | tr ' ' '\n' | xargs -P $J -I{} bash -c 'render_one {}'
echo "ALL DONE: $SEGS"
