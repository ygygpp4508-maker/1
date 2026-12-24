#!/bin/bash
# 33편 렌더 팩: 22편·26편 팩 위에 덮어쓸, 33편에서 바뀐 파일만 -> render_pack/33/patch.tgz (앞편 팩은 원격 창에서 먼저 풂)
set -e
cd /home/user/r33; mkdir -p render_pack/33
cd /home/user; find eng -type f -newermt "2026-12-24 00:00" -not -path "*/__pycache__/*" -not -path "*/clips/*_tmp/*" -not -path "*/clips/snow_thumb/*" -not -path "*/clips/snow_trip/segs/*" -not -path "*/clips/snow_trip/frames/*" -not -path "*/clips/snow_trip/sheet_*" -not -path "*/clips/snow_trip/*.mp4" -not -path "*/clips/snow_trip/audio/mix.wav" -not -path "*/clips/snow_trip/audio/final_audio.wav" -not -path "*/bounce/out*" -not -name ".pack*" > /tmp/pack.lst
grep "avatars_classic/sv_" /tmp/pack.lst > /tmp/pack_a.lst; grep -v "avatars_classic/sv_" /tmp/pack.lst > /tmp/pack_b.lst
rm -f /home/user/r33/render_pack/33/patch*.tgz
split -n l/2 -d /tmp/pack_a.lst /tmp/pack_a_                 # 깃허브 한 파일 100MB 제한 때문에 나눔
for k in 0 1; do tar cf - -T /tmp/pack_a_0$k | gzip -6 > /home/user/r33/render_pack/33/patch_a$k.tgz; done
tar czf /home/user/r33/render_pack/33/patch_b.tgz -T /tmp/pack_b.lst
wc -l < /tmp/pack.lst; ls -la /home/user/r33/render_pack/33
