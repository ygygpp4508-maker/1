#!/bin/bash
# 이 컴퓨터에서 본 렌더 (두 장면씩). usage: bash local_main.sh "<seg ...>"
one() {
  i=$1; cd /home/user/e39/eng/bounce
  RESUME=1 CHUNK=12 SEG=$i /tmp/bvenv/bin/python run.py clips/hundred_shields/story.py --out /tmp/main39b/$i --res 720x1280 --samples 8 --quality final --sheet-only > /tmp/main39b/$i.log 2>&1 || { echo "FAIL $i"; return; }
  s=seg_$(printf %02d $i).mp4
  ffmpeg -v error -y -framerate 24 -i /tmp/main39b/$i/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p /tmp/main39b/$s && cp /tmp/main39b/$s "/mnt/project-files/39편_방패만_100개_든_기사/render/" && echo "main $i $(ls /tmp/main39b/$i/frames | wc -l) $(date +%H:%M)"
}
export -f one
echo $1 | tr ' ' '\n' | xargs -P ${P:-2} -I{} bash -c 'one {}'
