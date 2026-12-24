#!/bin/bash
# 이 컴퓨터에서 본 렌더 (두 장면씩). usage: bash local_main.sh "<seg ...>"
one() {
  i=$1; cd /home/user/eng/bounce
  RESUME=1 CHUNK=12 SEG=$i /tmp/bvenv/bin/python run.py clips/king_shift/story.py --out /tmp/main32/$i --res 720x1280 --samples 8 --quality final --sheet-only > /tmp/main32/$i.log 2>&1 || { echo "FAIL $i"; return; }
  s=seg_$(printf %02d $i).mp4
  ffmpeg -v error -y -framerate 24 -i /tmp/main32/$i/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p /tmp/main32/$s && cp /tmp/main32/$s "/mnt/project-files/32편_레벨이_거꾸로_내려가는_용사/render/" && echo "main $i $(ls /tmp/main32/$i/frames | wc -l) $(date +%H:%M)"
}
export -f one
echo $1 | tr ' ' '\n' | xargs -P 2 -I{} bash -c 'one {}'
