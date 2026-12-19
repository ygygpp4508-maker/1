#!/bin/bash
# 12편 렌더 창(다른 클라우드 컨테이너)용: 미리보기 프레임 먼저, 그다음 본 렌더.
# usage: bash shorts12/remote_job.sh "<seg seg ...>" [pv|main|both]
#   미리보기: /mnt/project-files/12편_알바생_무시한_백화점/pvframes/<seg>/NNNN.png (540x960 s8 final, 장면마다 2~3장)
#   본 렌더 : /mnt/project-files/12편_알바생_무시한_백화점/render/seg_XX.mp4 (720x1280, 24fps, x264 crf 10 yuv444p)
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd)
SEGS="$1"; MODE="${2:-both}"
P="/mnt/project-files/12편_알바생_무시한_백화점"
(apt-get update >/dev/null 2>&1; apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libgbm1 libvulkan1 mesa-vulkan-drivers ffmpeg >/dev/null 2>&1) || true
if [ ! -x /tmp/bvenv/bin/python ]; then
  python3.13 -m venv /tmp/bvenv
  /tmp/bvenv/bin/pip install -q bpy==5.3.1 numpy pillow soundfile opencv-python-headless
fi
/tmp/bvenv/bin/python -c "import cv2" 2>/dev/null || /tmp/bvenv/bin/pip install -q opencv-python-headless
cp "$REPO/engine_ext/env/blender_shim.py" /tmp/bvenv/
printf '#!/bin/sh\nexec /tmp/bvenv/bin/python /tmp/bvenv/blender_shim.py "$@"\n' > /usr/local/bin/blender; chmod +x /usr/local/bin/blender
until [ -f "$P/pack/VERSION" ]; do echo "waiting for pack"; sleep 30; done
V=$(cat "$P/pack/VERSION")
if [ "$(cat /home/user/eng/.pack12 2>/dev/null)" != "$V" ]; then
  rm -rf /home/user/eng /tmp/w12; mkdir -p /home/user
  cat "$P"/pack/eng12.tgz.part* | tar xz -C /home/user
  echo "$V" > /home/user/eng/.pack12
fi
[ -d /tmp/fonts ] || tar xzf "$REPO/render_pack/10/fonts.tgz" -C /tmp
cd /home/user/eng/bounce
N=$(nproc); J=$(( N / 2 )); [ $J -lt 1 ] && J=1
mkdir -p /tmp/w12 "$P/pvframes" "$P/render"
pv_one() {
  i=$1; cd /home/user/eng/bounce; O=/tmp/w12/pv$i; mkdir -p $O
  SEG=$i /tmp/bvenv/bin/python run.py clips/dept_store/story.py --out $O --curves > $O.log 2>&1
  n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$O/bake.json'))['frames']))")
  a=$(( n/5 > 0 ? n/5 : 1 )); st=$(( n*3/10 > 0 ? n*3/10 : 1 ))
  FSTEP=$st SEG=$i /tmp/bvenv/bin/python run.py clips/dept_store/story.py --out $O --res 540x960 --samples 8 --quality final --frames $a-$n --sheet-only >> $O.log 2>&1
  mkdir -p "$P/pvframes/$i"; cp $O/frames/*.png "$P/pvframes/$i/"
  echo "pv $i frames $(ls $O/frames | wc -l)"
}
main_one() {
  i=$1; cd /home/user/eng/bounce; O=/tmp/w12/m$i
  RESUME=1 CHUNK=12 SEG=$i /tmp/bvenv/bin/python run.py clips/dept_store/story.py --out $O \
     --res 720x1280 --samples 8 --quality final --sheet-only > $O.log 2>&1
  f=/tmp/w12/seg_$(printf %02d $i).mp4
  ffmpeg -v error -y -framerate 24 -i $O/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p $f
  cp $f "$P/render/"
  echo "main $i frames $(ls $O/frames | wc -l)"
}
export -f pv_one main_one; export P
if [ "$MODE" != main ]; then echo $SEGS | tr ' ' '\n' | xargs -P $J -I{} bash -c 'pv_one {}'; fi
if [ "$MODE" != pv ]; then echo $SEGS | tr ' ' '\n' | xargs -P $J -I{} bash -c 'main_one {}'; fi
echo "ALL DONE ($MODE): $SEGS"
