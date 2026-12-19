#!/bin/bash
# 9편 본 렌더를 다른 클라우드 컨테이너에서 나눠 돌리기 (엔진+에셋 묶음: render_pack/9).
# usage: bash shorts9/remote_render.sh "<seg seg ...>"   -> results/9/seg_XX.mp4 (720x1280, 24fps, x264 crf 10 yuv444p)
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd)
SEGS="$1"
# 1) Blender(bpy) + 소프트웨어 OpenGL
(apt-get update >/dev/null 2>&1; apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libgbm1 libvulkan1 mesa-vulkan-drivers >/dev/null 2>&1) || true
if [ ! -x /tmp/bvenv/bin/python ]; then :; fi
/tmp/bvenv/bin/python -c "import scipy" 2>/dev/null || NEED=1
if [ ! -x /tmp/bvenv/bin/python ]; then
  python3.13 -m venv /tmp/bvenv
  /tmp/bvenv/bin/pip install -q bpy==5.3.1 numpy pillow soundfile
fi
/tmp/bvenv/bin/python -c 'import cv2' 2>/dev/null || /tmp/bvenv/bin/pip install -q opencv-python-headless scipy
cp "$REPO/engine_ext/env/blender_shim.py" /tmp/bvenv/
printf '#!/bin/sh\nexec /tmp/bvenv/bin/python /tmp/bvenv/blender_shim.py "$@"\n' > /usr/local/bin/blender; chmod +x /usr/local/bin/blender
# 2) 엔진 + 9편 에셋 + 폰트
mkdir -p /home/user && [ -d /home/user/eng ] || tar xzf "$REPO/render_pack/9/${PACK:-eng.tgz}" -C /home/user
[ -d /tmp/fonts ] || tar xzf "$REPO/render_pack/9/fonts.tgz" -C /tmp
# 3) 렌더 (코어 4개당 2줄)
N=$(nproc); J=$(( N / 2 )); [ $J -lt 1 ] && J=1
mkdir -p /tmp/main9 "$REPO/results/9"
render_one() {
  i=$1
  cd /home/user/eng/bounce
  RESUME=1 CHUNK=12 SEG=$i /tmp/bvenv/bin/python run.py clips/answer_night/story.py --out /tmp/main9/$i \
     --res 720x1280 --samples 8 --quality final --sheet-only > /tmp/main9/$i.log 2>&1
  ffmpeg -v error -y -framerate 24 -i /tmp/main9/$i/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p \
     "$REPO/results/9/seg_$(printf %02d $i).mp4"
  echo "seg $i frames $(ls /tmp/main9/$i/frames | wc -l)"
}
export -f render_one; export REPO
echo $SEGS | tr ' ' '\n' | xargs -P $J -I{} bash -c 'render_one {}'
echo "ALL DONE: $SEGS"
