#!/bin/bash
# 본 렌더 mp4 에서 미리보기용 프레임을 뽑음 (장면마다 60% 지점 한 장, 긴 장면은 20% 지점도) -> /tmp/pvm/<장면>/frames.  usage: bash pv_from_main.sh
R="/mnt/project-files/42편_답을_다_아는데_0점_맞는_아이/render"; mkdir -p /tmp/pvm
one() {
  i=$1; f="$R/seg_$(printf %02d $i).mp4"; [ -s "$R/fix/seg_$(printf %02d $i).mp4" ] && f="$R/fix/seg_$(printf %02d $i).mp4"
  [ -s "$f" ] || { echo "없음 $i"; return; }
  d=/tmp/pvm/$i/frames; rm -rf $d; mkdir -p $d
  n=$(ffprobe -v error -count_packets -select_streams v -show_entries stream=nb_read_packets -of csv=p=0 "$f")
  L="$(( n*6/10 ))"; [ $n -ge 85 ] && L="$(( n/5 )) $L"
  for k in $L; do ffmpeg -v error -y -i "$f" -vf "select=eq(n\,$k)" -frames:v 1 $d/$(printf %04d $((k+1))).png; done
}
export -f one; export R; seq 0 97 | xargs -P 4 -I{} bash -c 'one {}'
