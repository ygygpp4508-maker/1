#!/bin/bash
# 25편 렌더 팩: 22~24편 팩 위에 덮어쓸, 25편에서 바뀐 파일만 -> render_pack/25/patch.tgz (앞편 팩은 원격 창에서 먼저 풂)
set -e
cd /home/user/1; mkdir -p render_pack/25
cd /home/user; find eng -type f -newermt "2026-12-22 13:55" -not -path "*/__pycache__/*" -not -path "*/clips/*_tmp/*" -not -path "*/clips/early_thumb/*" -not -path "*/clips/early_photo/*" -not -path "*/clips/*/audio/*" -not -path "eng/assets/sfx/*" -not -path "*/segs/*" -not -path "*/bounce/out*" -not -name ".pack*" > /tmp/pack.lst
tar czf /home/user/1/render_pack/25/patch.tgz -T /tmp/pack.lst
wc -l < /tmp/pack.lst; ls -la /home/user/1/render_pack/25
