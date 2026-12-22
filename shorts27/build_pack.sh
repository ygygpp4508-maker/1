#!/bin/bash
# 27편 렌더 팩: 22편·23편 팩 위에 덮어쓸, 27편에서 바뀐 파일만 -> render_pack/27/patch.tgz (앞편 팩은 원격 창에서 먼저 풂)
set -e
cd /home/user/1; mkdir -p render_pack/27
cd /home/user; find eng -type f -newermt "2026-12-22 17:09" -not -path "*/__pycache__/*" -not -path "*/clips/*_tmp/*" -not -path "*/clips/achoo_thumb/*" -not -path "*/bounce/out*" -not -path "*/achoo/segs/*" -not -path "*/achoo/frames/*" -not -name ".pack*" > /tmp/pack.lst
grep "avatars_classic/ac_" /tmp/pack.lst > /tmp/pack_a.lst; grep -v "avatars_classic/ac_" /tmp/pack.lst > /tmp/pack_b.lst
rm -f /home/user/1/render_pack/27/patch*.tgz
split -n l/2 -d /tmp/pack_a.lst /tmp/pack_a_                 # 깃허브 한 파일 100MB 제한 때문에 나눔
for k in 0 1; do tar cf - -T /tmp/pack_a_0$k | gzip -6 > /home/user/1/render_pack/27/patch_a$k.tgz; done
tar czf /home/user/1/render_pack/27/patch_b.tgz -T /tmp/pack_b.lst
wc -l < /tmp/pack.lst; ls -la /home/user/1/render_pack/27
