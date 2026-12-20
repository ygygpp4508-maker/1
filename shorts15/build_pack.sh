#!/bin/bash
# 15편 렌더 팩: /home/user/eng 전체(npc_raise 클립 포함) -> render_pack/15/eng.tgz.part* (90MB 조각) + fonts.tgz
set -e
cd /home/user/1; mkdir -p render_pack/15; rm -f render_pack/15/eng.tgz.part*
tar cz -C /home/user --exclude='eng/.pack*' --exclude='eng/bounce/out*' --exclude='eng/bounce/clips/*/segs' --exclude='eng/bounce/clips/*/frames' --exclude='eng/bounce/clips/*/out*.mp4' eng | split -b 90M - render_pack/15/eng.tgz.part
cp render_pack/14/fonts.tgz render_pack/15/
ls -la render_pack/15
