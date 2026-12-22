#!/bin/bash
# 22편 완성본 합치기: 렌더 창들의 seg_XX.mp4 (또는 /tmp/main22/<i>/frames) -> clip/segs/<i> (+bake 다시 계산)
# -> 효과음 믹스 + 색보정 -> overlay.py (1080x1920 업스케일 + 3편 스타일 아래 자막)
# usage: bash final.sh
set -e
E=/home/user/eng/bounce; C=$E/clips/clean_skill
RES=${RES:-"/mnt/project-files/22편_청소_스킬_헌터/render"}
[ -n "$SKIPSEG" ] && SEGLIST=" "
for i in ${SEGLIST:-$(seq 0 46)}; do
  d=$C/segs/$i; rm -rf $d; mkdir -p $d/frames
  m="$RES/seg_$(printf %02d $i).mp4"
  if [ -f /tmp/main22/$i/frames/0001.png ] && [ ! -f "$m" ] && grep -q DONE$i /tmp/main22/$i.log; then
    cp /tmp/main22/$i/frames/*.png $d/frames/
  else
    ffmpeg -v error -i "$m" -start_number 1 $d/frames/%04d.png
  fi
  # 장면 첫 몇 프레임은 기본 표정·자세에서 튀어 바뀐다: hold0.txt 의 "<seg> <k>" 만큼 앞 프레임을 k+1 번째로 덮는다
  k=$(awk -v s=$i '$1==s{print $2}' /home/user/1/shorts22/hold0.txt 2>/dev/null)
  for j in $(seq 1 ${k:-0}); do cp $d/frames/$(printf %04d $((k+1))).png $d/frames/$(printf %04d $j).png; done
  # 한 번에 바뀌는 물건(발자국->얼룩, 검은 문 사라짐)은 dissolve.txt 의 "<seg> <a> <b>" (0부터) 사이를 부드럽게 섞는다
  /tmp/bvenv/bin/python - $i $d/frames <<'PY'
import sys, os
from PIL import Image
seg, d = sys.argv[1:]
for l in open('/home/user/1/shorts22/dissolve.txt'):
    s, a, b = l.split()
    if s == seg:
        a, b = int(a), int(b)
        A, B = [Image.open(os.path.join(d, '%04d.png' % (k + 1))).convert('RGB') for k in (a, b)]
        for k in range(a + 1, b):
            Image.blend(A, B, (k - a) / (b - a)).save(os.path.join(d, '%04d.png' % (k + 1)))
PY
  (cd $E && SEG=$i /tmp/bvenv/bin/python run.py clips/clean_skill/story.py --out $d --curves > $d/bake.log 2>&1)
  echo "seg $i $(ls $d/frames | wc -l) / $(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('$d/bake.json'))['frames']))")"
done
[ -n "$SEGONLY" ] && exit 0
cd $E && /tmp/bvenv/bin/python tools/story_render.py clips/clean_skill --only-post --grade ${GRADE:-none} 2>&1 | tail -3
cd /home/user/1/shorts22 && /tmp/bvenv/bin/python overlay.py $C /tmp/fonts/fonts /tmp/final22.mp4 ${JOBS:-4}
