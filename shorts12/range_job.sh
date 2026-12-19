#!/bin/bash
# 긴 장면을 프레임 구간으로 나눠 렌더: bash shorts12/range_job.sh <seg> <a-b>
# 결과 PNG -> /mnt/project-files/12편_알바생_무시한_백화점/rframes/<seg>/NNNN.png
set -e
REPO=$(cd "$(dirname "$0")/.." && pwd)
I=$1; FR=$2
P="/mnt/project-files/12편_알바생_무시한_백화점"
bash "$REPO/shorts12/remote_job.sh" "" main >/dev/null 2>&1 || true     # 환경 설치 + pack 풀기만
cd /home/user/eng/bounce
O=/tmp/w12/r$I; mkdir -p $O "$P/rframes/$I"
RESUME=1 CHUNK=6 SEG=$I /tmp/bvenv/bin/python run.py clips/dept_store/story.py --out $O \
   --res 720x1280 --samples 8 --quality final --frames $FR --sheet-only > $O.log 2>&1
cp $O/frames/*.png "$P/rframes/$I/"
echo "range $I $FR done: $(ls $O/frames | wc -l) frames"
