#!/bin/bash
# 37편 렌더 팩: 22편·26편 팩 위에 덮어쓸, 37편에서 바뀐 파일만 -> render_pack/37/patch.tgz (앞편 팩은 원격 창에서 먼저 풂)
set -e
cd /home/user/r37; mkdir -p render_pack/37
cd /home/user; find eng -type f -newer /home/user/eng/.base37 -not -path "*/__pycache__/*" -not -path "*/clips/*_tmp/*" -not -path "*/clips/fake_thumb/*" -not -path "*/clips/zero_thumb/*" -not -path "*/clips/fake_shelter/*" -not -path "*/clips/zero_meter/segs/*" -not -path "*/clips/zero_meter/frames/*" -not -path "*/clips/zero_meter/sheet_*" -not -path "*/clips/zero_meter/*.mp4" -not -path "*/clips/zero_meter/audio/mix.wav" -not -path "*/clips/zero_meter/audio/final_audio.wav" -not -path "*/bounce/out*" -not -name ".pack*" > /tmp/pack.lst
grep "avatars_classic/zr_" /tmp/pack.lst > /tmp/pack_a.lst || true; rm -f /tmp/pack_a_*; grep -v "avatars_classic/zr_" /tmp/pack.lst > /tmp/pack_b.lst
rm -f /home/user/r37/render_pack/37/patch*.tgz
split -n l/2 -d /tmp/pack_a.lst /tmp/pack_a_                 # 깃허브 한 파일 100MB 제한 때문에 나눔
for k in 0 1; do [ -s /tmp/pack_a_0$k ] && tar cf - -T /tmp/pack_a_0$k | gzip -6 > /home/user/r37/render_pack/37/patch_a$k.tgz; done; true
tar czf /home/user/r37/render_pack/37/patch_b.tgz -T /tmp/pack_b.lst
wc -l < /tmp/pack.lst; ls -la /home/user/r37/render_pack/37
