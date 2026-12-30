#!/bin/bash
# 43편 렌더 팩: 22편·26편 팩 위에 덮어쓸, 43편에서 바뀐 파일만 -> render_pack/43/patch.tgz (앞편 팩은 원격 창에서 먼저 풂)
set -e
cd /home/user/r42; mkdir -p render_pack/43
cd /home/user/e43; find eng -type f -newer /home/user/e43/eng/.base43 -not -path "*/__pycache__/*" -not -path "*/clips/*_tmp/*" -not -path "*/avatars_classic/vt_*" -not -path "*/clips/lv1_thumb/*" -not -path "*/avatars_classic/zt_*" -not -path "*/clips/zero_score/*" -not -name ".zt*" -not -path "*/clips/fake_thumb/*" -not -path "*/clips/play_dead/*" -not -path "*/avatars_classic/jj_*" -not -path "*/avatars_classic/kk_*" -not -path "*/clips/fake_master/*" -not -path "*/clips/dead_thumb/*" -not -path "*/clips/vault_thumb/*" -not -path "*/clips/fake_shelter/*" -not -path "*/clips/lv1_guild/segs/*" -not -path "*/clips/lv1_guild/frames/*" -not -path "*/clips/lv1_guild/sheet_*" -not -path "*/clips/lv1_guild/*.mp4" -not -path "*/clips/lv1_guild/audio/mix.wav" -not -path "*/clips/lv1_guild/audio/final_audio.wav" -not -path "*/bounce/out*" -not -name ".pack*" -not -name ".lg*" -not -name ".yr*" > /tmp/pack.lst
grep "avatars_classic/lg_" /tmp/pack.lst > /tmp/pack_a.lst || true; rm -f /tmp/pack_a_*; grep -v "avatars_classic/lg_" /tmp/pack.lst | grep -v "clips/lv1_guild" > /tmp/pack_b.lst; grep "clips/lv1_guild" /tmp/pack.lst > /tmp/pack_c.lst
rm -f /home/user/r42/render_pack/43/patch*.tgz
split -n l/2 -d /tmp/pack_a.lst /tmp/pack_a_                 # 깃허브 한 파일 100MB 제한 때문에 나눔
for k in 0 1; do [ -s /tmp/pack_a_0$k ] && tar cf - --sort=name -T /tmp/pack_a_0$k | gzip -n6 > /home/user/r42/render_pack/43/patch_a$k.tgz; done; true
tar czf /home/user/r42/render_pack/43/patch_b.tgz -T /tmp/pack_b.lst
tar czf /home/user/r42/render_pack/43/patch_c.tgz -T /tmp/pack_c.lst; wc -l < /tmp/pack.lst; ls -la /home/user/r42/render_pack/43

# 공유 폴더로 (바뀐 것만), 판 올리기: PUB=1
if [ -n "$PUB" ]; then K="/mnt/project-files/43편_레벨_1만_뽑는_길드/work/렌더팩"
  for p in /home/user/r42/render_pack/43/patch*.tgz; do cmp -s "$p" "$K/$(basename $p)" || { cp "$p" "$K/.tmp" && mv "$K/.tmp" "$K/$(basename $p)"; echo "올림 $(basename $p)"; }; done
  cp /home/user/r42/shorts43/queue.sh "$K/.q" && mv "$K/.q" "$K/queue.sh"; echo $(( $(cat "$K/ver.txt") + 1 )) > "$K/ver.txt"; echo "판 $(cat "$K/ver.txt")"; fi
