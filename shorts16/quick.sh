#!/bin/bash
# 빠른 구도 점검: bash quick.sh "0 1 2" [res] -> /tmp/q/<seg>/frames, 모음 /tmp/q/sheet.jpg
RES=${RES:-270x480}
cd /home/user/eng/bounce
one() { i=$1; O=/tmp/q/$i; rm -rf $O; mkdir -p $O
  SEG=$i /tmp/bvenv/bin/python run.py clips/cat_sword/story.py --out $O --curves > $O.log 2>&1
  n=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$O/bake.json'))['frames']))")
  a=$(( n/6 > 0 ? n/6 : 1 )); st=$(( n/3 > 0 ? n/3 : 1 ))
  FSTEP=$st SEG=$i /tmp/bvenv/bin/python run.py clips/cat_sword/story.py --out $O --res $RES --samples 4 --quality preview --frames $a-$n --sheet-only >> $O.log 2>&1
}
export -f one; export RES
echo $1 | tr ' ' '\n' | xargs -P ${J:-4} -I{} bash -c 'one {}'
/tmp/bvenv/bin/python - "$1" <<'P'
import sys, glob
from PIL import Image, ImageDraw
segs=sys.argv[1].split(); rows=[]
for s in segs:
    fs=sorted(glob.glob('/tmp/q/%s/frames/*.png'%s))[:3]
    rows.append((s,[Image.open(f).convert('RGB') for f in fs]))
w,h=270,480
o=Image.new('RGB',(w*3+40,h*len(rows)),'white'); d=ImageDraw.Draw(o)
for r,(s,ims) in enumerate(rows):
    d.text((5,r*h+5),s,fill='black')
    for c,im in enumerate(ims): o.paste(im.resize((w,h)),(40+c*w,r*h))
o.save('/tmp/q/sheet.jpg',quality=85)
P
