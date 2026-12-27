#!/bin/bash
# 한 장면의 프레임 일부만 본 렌더 (창 여러 개로 나눠 그릴 때). 결과 PNG -> render/part/<seg>/
# usage: bash shorts38/remote_part.sh <seg> <첫 프레임> <끝 프레임> [samples]
set -e
i=$1; A=$2; B=$3; S=${4:-8}; REPO=$(cd "$(dirname "$0")/.." && pwd)
bash "$REPO/shorts38/remote_job.sh" "" main                      # 엔진 준비만
D="/mnt/project-files/38편_사기꾼_사부의_진짜_제자/render/part/$i"; mkdir -p "$D"
cd /home/user/e38/eng/bounce; M=$(( (A + B) / 2 ))
half() { SEG=$i /tmp/bvenv/bin/python run.py clips/fake_master/story.py --out /tmp/part38/$i-$1 --res 720x1280 --samples $S --quality final --frames $1-$2 --sheet-only > /tmp/part38/$i-$1.log 2>&1; }
mkdir -p /tmp/part38; half $A $M & P=$!; half $((M + 1)) $B; wait $P
cp /tmp/part38/$i-$A/frames/*.png /tmp/part38/$i-$((M + 1))/frames/*.png "$D/"
N=0; for k in $(seq $A $B); do [ -s "$D/$(printf %04d $k).png" ] && N=$((N + 1)); done
echo "PART DONE: $i $A-$B ($N / $((B - A + 1)))"
