#!/bin/bash
# 내 엔진으로 본 렌더 줄서기 (자리 맡기는 remote_queue.sh 와 같음).  usage: bash main_lq.sh "<f13 f18 ... 21 23>" [jobs]
export R=$(ls -d /mnt/project-files/39편*/render)
one() { i=$1; k=${i#f}; s=$(printf %02d $k); D=$R; [ "$k" != "$i" ] && D=$R/fix; [ -s $D/seg_$s.mp4 ] && return
  mkdir $R/claim/$i.0 2>/dev/null || return
  cd /home/user/e39/eng/bounce; O=/tmp/ml/$i; mkdir -p $O
  for t in 1 2 3; do RESUME=1 CHUNK=12 SEG=$k /tmp/bvenv/bin/python run.py clips/hundred_shields/story.py --out $O --res 720x1280 --samples 8 --quality final --sheet-only >> $O.log 2>&1
    n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$O/bake.json'))['frames']))"); g=$(ls $O/frames/*.png 2>/dev/null | wc -l); [ "$n" = "$g" ] && break; done
  [ "$n" = "$g" ] || { rmdir $R/claim/$i.0; echo "FAIL $i $g/$n"; return; }
  ffmpeg -v error -y -framerate 24 -i $O/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p /tmp/ml/$i.mp4 && cp /tmp/ml/$i.mp4 $D/seg_$s.tmp && mv $D/seg_$s.tmp $D/seg_$s.mp4 && echo "main $i $n $(date +%H:%M)"; rm -rf $O/frames; }
export -f one; echo $1 | tr ' ' '\n' | xargs -P ${2:-2} -I{} bash -c 'one {}'; echo "LQ DONE"
