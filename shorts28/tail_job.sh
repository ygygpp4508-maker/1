#!/bin/bash
# 장면 하나의 뒷부분만 다시 렌더해 이미 있는 프레임과 합침 (같은 창에 /tmp/main28/<seg>/frames 가 있을 때). usage: bash shorts28/tail_job.sh 48 80 102
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd); i=$1; a=$2; b=$3; O=/tmp/tail28/$i
tar xzf "$REPO/render_pack/28/patch_d.tgz" -C /home/user; rm -rf $O; mkdir -p $O; cd /home/user/eng/bounce
SEG=$i /tmp/bvenv/bin/python run.py clips/pirate_chest/story.py --out $O --curves > $O.log 2>&1
SEG=$i CHUNK=12 /tmp/bvenv/bin/python run.py clips/pirate_chest/story.py --out $O --res 720x1280 --samples 8 --quality final --frames $a-$b --sheet-only >> $O.log 2>&1
cp $O/frames/*.png /tmp/main28/$i/frames/
s=$(printf %02d $i); ffmpeg -v error -y -framerate 24 -i /tmp/main28/$i/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p /tmp/main28/seg_$s.mp4
cp /tmp/main28/seg_$s.mp4 "/mnt/project-files/28편_해적왕의_보물_상자/render/"; echo "TAIL DONE $i $(ls /tmp/main28/$i/frames | wc -l)"
