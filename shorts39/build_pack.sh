#!/bin/bash
# 39편 렌더 팩: 22편·26편 팩 위에 덮어쓸, 39편에서 바뀐 파일만 -> render_pack/39/patch.tgz (앞편 팩은 원격 창에서 먼저 풂)
set -e
cd /home/user/repo; mkdir -p render_pack/39
cd /home/user/e39; find eng -type f -newer /home/user/e39/eng/.base39 -not -path "*/__pycache__/*" -not -path "*/clips/*_tmp/*" -not -path "*/clips/fake_thumb/*" -not -path "*/clips/play_dead/*" -not -path "*/avatars_classic/jj_*" -not -path "*/clips/dead_thumb/*" -not -path "*/clips/shield_thumb/*" -not -path "*/clips/fake_shelter/*" -not -path "*/clips/shield_thumb/*" -not -path "*/clips/hundred_shields/segs/*" -not -path "*/clips/hundred_shields/frames/*" -not -path "*/clips/hundred_shields/sheet_*" -not -path "*/clips/hundred_shields/*.mp4" -not -path "*/clips/hundred_shields/audio/mix.wav" -not -path "*/clips/hundred_shields/audio/final_audio.wav" -not -path "*/bounce/out*" -not -name ".pack*" > /tmp/pack.lst
grep "avatars_classic/sd_" /tmp/pack.lst > /tmp/pack_a.lst || true; rm -f /tmp/pack_a_*; grep -v "avatars_classic/sd_" /tmp/pack.lst > /tmp/pack_b.lst
rm -f /home/user/repo/render_pack/39/patch*.tgz
split -n l/2 -d /tmp/pack_a.lst /tmp/pack_a_                 # 깃허브 한 파일 100MB 제한 때문에 나눔
for k in 0 1; do [ -s /tmp/pack_a_0$k ] && tar cf - -T /tmp/pack_a_0$k | gzip -6 > /home/user/repo/render_pack/39/patch_a$k.tgz; done; true
tar czf /home/user/repo/render_pack/39/patch_b.tgz -T /tmp/pack_b.lst
wc -l < /tmp/pack.lst; ls -la /home/user/repo/render_pack/39
