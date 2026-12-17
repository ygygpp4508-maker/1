#!/bin/bash
# 100프레임 미리보기용 렌더: 장면(세그먼트)마다 FSTEP 프레임 간격으로 몇 장씩 -> /tmp/pv/<seg>/frames
# usage: render_preview.sh <engine_root> <clip_name> [fstep] [jobs] [segs...]
ENG=$1; CLIP=$2; STEP=${3:-26}; JOBS=${4:-3}; shift 4
cd "$ENG"
N=$(/tmp/bvenv/bin/python -c "import json;print(len(json.load(open('bounce/clips/$CLIP/plan.json'))['beats']))")
SEGS=${@:-$(seq 0 $((N-1)))}
for i in $SEGS; do
  echo "SEG=$i FSTEP=$STEP /tmp/bvenv/bin/python bounce/run.py bounce/clips/$CLIP/story.py --fps 24 --res 720x1280 --samples 8 --sheet-only --out /tmp/pv/$i > /tmp/pv_log_$i.txt 2>&1; echo seg $i \$(ls /tmp/pv/$i/frames 2>/dev/null | wc -l)"
done | xargs -P $JOBS -I{} bash -c "{}"
