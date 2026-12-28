#!/bin/bash
# 내 엔진(/home/user/e39/eng)으로 본 렌더 -> render/fix/seg_XX.mp4.  usage: bash main_local.sh "<seg ...>" [jobs]
export D=$(ls -d /mnt/project-files/39편*/render)/fix
one() { i=$1; s=$(printf %02d $i); cd /home/user/e39/eng/bounce; O=/tmp/ml/$i; rm -rf $O; mkdir -p $O
  for t in 1 2 3; do RESUME=1 CHUNK=12 SEG=$i /tmp/bvenv/bin/python run.py clips/hundred_shields/story.py --out $O --res 720x1280 --samples 8 --quality final --sheet-only >> $O.log 2>&1
    n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$O/bake.json'))['frames']))"); g=$(ls $O/frames/*.png 2>/dev/null | wc -l); [ "$n" = "$g" ] && break; done
  [ "$n" = "$g" ] || { echo "FAIL $i $g/$n"; return; }
  ffmpeg -v error -y -framerate 24 -i $O/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p /tmp/ml/seg_$s.mp4 && cp /tmp/ml/seg_$s.mp4 "$D/seg_$s.tmp" && mv "$D/seg_$s.tmp" "$D/seg_$s.mp4" && echo "main $i $n"; }
export -f one; echo $1 | tr ' ' '\n' | xargs -P ${2:-2} -I{} bash -c 'one {}'; echo "LOCAL DONE"
