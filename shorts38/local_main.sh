#!/bin/bash
# 이 컴퓨터에서 본 렌더 (두 장면씩). usage: bash local_main.sh "<seg ...>"
one() {
  i=$1; cd /home/user/e38/eng/bounce
  RESUME=1 CHUNK=12 SEG=$i /tmp/bvenv/bin/python run.py clips/fake_master/story.py --out /tmp/main38b/$i --res 720x1280 --samples 8 --quality final --sheet-only > /tmp/main38b/$i.log 2>&1 || { echo "FAIL $i"; return; }
  s=seg_$(printf %02d $i).mp4
  ffmpeg -v error -y -framerate 24 -i /tmp/main38b/$i/frames/%04d.png -c:v libx264 -crf 10 -preset slow -pix_fmt yuv444p /tmp/main38b/$s && cp /tmp/main38b/$s "/mnt/project-files/38편_사기꾼_사부의_진짜_제자/render/" && echo "main $i $(ls /tmp/main38b/$i/frames | wc -l) $(date +%H:%M)"
}
export -f one
echo $1 | tr ' ' '\n' | xargs -P ${P:-2} -I{} bash -c 'one {}'
