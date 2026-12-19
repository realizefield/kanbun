#!/bin/sh
# 共通テスト演習編を作り直す: sh mk.sh
#   Web版 ../../kyotsu.html と、印刷用PDF ../../kyotsu-mondai.pdf・kyotsu-kaitou.pdf
#   フォント（NotoSerifJP.ttf, ZenMaruGothic-*.ttf）を $KOUT/fonts に置いておくこと
KOUT=${KOUT:-/home/user/kout}; export KOUT
cd "$(dirname "$0")"
python3 build_kyotsu.py || exit 1
for f in kyotsu-mondai kyotsu-kaitou; do
  google-chrome --headless=new --no-sandbox --disable-gpu --no-pdf-header-footer --run-all-compositor-stages-before-draw --virtual-time-budget=20000 --print-to-pdf="$KOUT/$f.pdf" "file://$KOUT/$f.html" 2>/dev/null
  cp "$KOUT/$f.pdf" ../../; mkdir -p ../../print; cp "$KOUT/$f.pdf" ../../print/
done
rm -rf __pycache__ ../../practice/tools/__pycache__
