#!/bin/bash
# 헤어 시안 렌더 (창 하나 몫): bash engine_ext/hx_render.sh <views 예: 0 | 123> <style ...>
#   준비: 엔진(render_pack/16) + bpy 설치 → assets 빌드 → /mnt/project-files/헤어_시안_50종/renders/<hx_..>_<view>.png
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd); V="$1"; shift
OUT=/mnt/project-files/헤어_시안_50종/renders; mkdir -p $OUT
if [ ! -x /tmp/bvenv/bin/python ]; then
  (apt-get update >/dev/null 2>&1; apt-get install -y libegl1 libegl-mesa0 libgl1-mesa-dri libgbm1 libvulkan1 mesa-vulkan-drivers >/dev/null 2>&1) || true
  python3.13 -m venv /tmp/bvenv && /tmp/bvenv/bin/pip install -q bpy==5.3.1 numpy pillow
fi
cp "$REPO/engine_ext/env/blender_shim.py" /tmp/bvenv/
printf '#!/bin/sh\nexec /tmp/bvenv/bin/python /tmp/bvenv/blender_shim.py "$@"\n' > /usr/local/bin/blender; chmod +x /usr/local/bin/blender
[ -d /home/user/eng ] || { mkdir -p /home/user; cat "$REPO"/render_pack/16/eng.tgz.part* | tar xz -C /home/user; }
arr=("$@"); n=${#arr[@]}; P=$(nproc)
for ((j=0;j<P;j++)); do
 ( sub=(); for ((i=j;i<n;i+=P)); do sub+=("${arr[$i]}"); done; [ ${#sub[@]} -eq 0 ] && exit 0
   cd /home/user/eng; /tmp/bvenv/bin/python $REPO/engine_ext/hx_lookbook.py /home/user/eng "${sub[@]}" > /tmp/hxb$j.log 2>&1
   items=(); for s in "${sub[@]}"; do c=$(/tmp/bvenv/bin/python -c "import sys;sys.path.insert(0,'$REPO/engine_ext');import hx_hair as X;print(X.STYLES['$s'][2])"); f=ct_danbi_neutral; case $c in 짧은머리|부시시) f=ct_cheonhwi_neutral;; esac; items+=("$s:$f"); done
   HXV=$V HXS=12 blender -b --python $REPO/engine_ext/hx_view.py -- /home/user/eng $OUT "${items[@]}" > /tmp/hxr$j.log 2>&1 ) &
done
wait; echo DONE $(ls $OUT | wc -l)
