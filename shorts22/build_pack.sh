#!/bin/bash
# 22편 렌더 팩: /home/user/eng 전체(clean_skill 클립 포함) -> render_pack/22/eng.tgz.part* (90MB 조각) + fonts.tgz
set -e
cd /home/user/1; mkdir -p render_pack/22; rm -f render_pack/22/eng.tgz.part* render_pack/22/patch*.tgz
tar cz -C /home/user --exclude='eng/.pack*' --exclude='eng/bounce/out*' eng | split -b 90M - render_pack/22/eng.tgz.part
cp render_pack/18/fonts.tgz render_pack/22/
ls -la render_pack/22
