#!/bin/bash
# 이 컴퓨터에서 본 렌더 (두 장면씩). usage: bash local_main.sh "<seg ...>"
one() {
  i=$1; cd /home/user/e38/eng/bounce
  RESUME=1 CHUNK=12 SEG=$i /tmp/bvenv/bin/python run.py clips/play_dead/story.py --out /tmp/main38/$i --res 720x1280 --samples 8 --quality final --sheet-only > /tmp/main38/$i.log 2>&1 || { echo "FAIL $i"; return; }
  s=seg_$(printf %02d $i).mp4
  ffmpeg -v error -y -framerate 24 -i /tmp/main38/$i/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p /tmp/main38/$s && cp /tmp/main38/$s "/mnt/project-files/38편_죽은_척만_하는_최강_헌터/render/" && echo "main $i $(ls /tmp/main38/$i/frames | wc -l) $(date +%H:%M)"
}
export -f one
echo $1 | tr ' ' '\n' | xargs -P ${P:-2} -I{} bash -c 'one {}'
