#!/bin/bash
# 32편 렌더 팩: 22편·26편 팩 위에 덮어쓸, 32편에서 바뀐 파일만 -> render_pack/32/patch.tgz (앞편 팩은 원격 창에서 먼저 풂)
set -e
# 두 번째부터: `bash build_pack.sh c` = 큰 묶음은 그대로 두고 그 뒤 바뀐 파일만 patch_c.tgz 로
if [ "$1" = c ]; then
  cd /home/user; find eng -type f -newer /home/user/1/render_pack/32/patch_b.tgz -not -path "*/__pycache__/*" -not -path "*/clips/king_thumb/*" -not -path "*/clips/king_shift/segs/*" -not -path "*/clips/king_shift/frames/*" -not -name "*.mp4" -not -name "mix.wav" -not -name "final_audio.wav" -not -path "*/bounce/out*" -not -name ".pack*" > /tmp/pack_c.lst
  grep "avatars_classic/mg_" /tmp/pack_c.lst > /tmp/pack_d.lst; grep -v "avatars_classic/mg_" /tmp/pack_c.lst > /tmp/pack_c1.lst
  rm -f /home/user/1/render_pack/32/patch_[cd]*.tgz
  tar cf - -T /tmp/pack_c1.lst | gzip -6 > /home/user/1/render_pack/32/patch_c.tgz &
  if [ -s /tmp/pack_d.lst ]; then split -n l/2 -d /tmp/pack_d.lst /tmp/pack_d_; for k in 0 1; do tar cf - -T /tmp/pack_d_0$k | gzip -6 > /home/user/1/render_pack/32/patch_d$k.tgz & done; fi
  wait; ls -la /home/user/1/render_pack/32; exit 0
fi
cd /home/user/1; mkdir -p render_pack/32
cd /home/user; find eng -type f -newermt "2026-12-24 12:13" -not -path "*/__pycache__/*" -not -path "*/clips/*_tmp/*" -not -path "*/clips/king_thumb/*" -not -path "*/clips/king_shift/segs/*" -not -path "*/clips/king_shift/frames/*" -not -path "*/clips/king_shift/sheet_*" -not -path "*/clips/king_shift/*.mp4" -not -path "*/clips/king_shift/audio/mix.wav" -not -path "*/clips/king_shift/audio/final_audio.wav" -not -path "*/bounce/out*" -not -name ".pack*" > /tmp/pack.lst
grep "avatars_classic/mg_" /tmp/pack.lst > /tmp/pack_a.lst; grep -v "avatars_classic/mg_" /tmp/pack.lst > /tmp/pack_b.lst
rm -f /home/user/1/render_pack/32/patch*.tgz
split -n l/2 -d /tmp/pack_a.lst /tmp/pack_a_                 # 깃허브 한 파일 100MB 제한 때문에 나눔
for k in 0 1; do tar cf - -T /tmp/pack_a_0$k | gzip -6 > /home/user/1/render_pack/32/patch_a$k.tgz; done
tar czf /home/user/1/render_pack/32/patch_b.tgz -T /tmp/pack_b.lst
wc -l < /tmp/pack.lst; ls -la /home/user/1/render_pack/32
