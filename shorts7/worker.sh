#!/bin/bash
# 7편 본 렌더 분산 작업자. 사용법: bash worker.sh <장면번호...>   (예: bash worker.sh 17 24)
# 1) 블렌더(bpy 5.3.1) 설치  2) 엔진+클립 풀기  3) 장면별 720x1280 s8 final 렌더  4) 프레임을 공유 폴더로 복사
set -e
K="/mnt/project-files/7편_모래시계_안의_마을/render_kit"
OUT="/mnt/project-files/7편_모래시계_안의_마을/render_frames"
if [ ! -x /tmp/bvenv/bin/python ]; then
  (apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libgbm1 >/dev/null 2>&1 || (apt-get update >/dev/null && apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libgbm1 >/dev/null))
  python3.13 -m venv /tmp/bvenv && /tmp/bvenv/bin/pip install -q bpy==5.3.1 numpy pillow soundfile opencv-python-headless
  cp "$K/blender_shim.py" /tmp/bvenv/
fi
if [ ! -x /usr/local/bin/blender ]; then
  printf '#!/bin/sh\nexec /tmp/bvenv/bin/python /tmp/bvenv/blender_shim.py "$@"\n' > /usr/local/bin/blender
  chmod +x /usr/local/bin/blender
fi
[ -d /home/user/eng/bounce ] || (cd /home/user && tar xzf "$K/eng7.tgz")
# 수정된 세트 파일이 키트에 있으면 덮어쓰기 (예: 새벽 장면 모래 줄기 제거)
[ -f "$K/sand_village.py" ] && cp "$K/sand_village.py" /home/user/eng/bounce/render/setlib/sand_village.py
cd /home/user/eng/bounce
for i in "$@"; do
  RESUME=1 CHUNK=12 SEG=$i /tmp/bvenv/bin/python run.py clips/hourglass_world/story.py --out /tmp/main7/$i --res 720x1280 --samples 8 --quality final --sheet-only > /tmp/main7_$i.log 2>&1
  mkdir -p "$OUT/$i"
  cp /tmp/main7/$i/frames/*.png "$OUT/$i/"
  cp /tmp/main7/$i/bake.json "$OUT/$i/"
  echo "seg $i done $(ls $OUT/$i/*.png | wc -l) frames"
done
