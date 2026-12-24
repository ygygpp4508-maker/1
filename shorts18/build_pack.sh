#!/bin/bash
# 18편 렌더 팩: /home/user/eng 전체(grass_isle 클립 포함) -> render_pack/18/eng.tgz.part* (90MB 조각) + fonts.tgz
set -e
cd /home/user/1; mkdir -p render_pack/18; rm -f render_pack/18/eng.tgz.part*
tar cz -C /home/user --exclude='eng/.pack*' --exclude='eng/bounce/out*' eng | split -b 90M - render_pack/18/eng.tgz.part
cp render_pack/17/fonts.tgz render_pack/18/
ls -la render_pack/18
