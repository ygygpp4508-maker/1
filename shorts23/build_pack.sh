#!/bin/bash
# 23편 렌더 팩: 22편 팩(render_pack/22) 위에 덮어쓸, 오늘 바뀐 파일만 -> render_pack/23/patch.tgz (22편 팩은 원격 창에서 먼저 풂)
set -e
cd /home/user/1; mkdir -p render_pack/23
cd /home/user; find eng -type f -newermt "2026-12-22 07:40" -not -path "*/__pycache__/*" -not -path "*/clips/door_tmp/*" -not -path "*/clips/door_thumb/*" -not -path "*/bounce/out*" -not -name ".pack*" > /tmp/pack.lst
tar czf /home/user/1/render_pack/23/patch.tgz -T /tmp/pack.lst
wc -l < /tmp/pack.lst; ls -la /home/user/1/render_pack/23
