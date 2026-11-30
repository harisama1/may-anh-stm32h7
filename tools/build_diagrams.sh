#!/usr/bin/env bash
# Dựng toàn bộ hình draw.io: Mermaid (.mmd) -> .drawio, sinh XML, rồi xuất PNG có nhúng sơ đồ (mở lại được bằng draw.io).
# Chạy: bash tools/build_diagrams.sh   (từ thư mục gốc may_anh)
set -e
SRC=docs/img/drawio; OUT=docs/img
python3 tools/gen_drawio_xml.py "$SRC"
for m in "$SRC"/*.mmd; do
  d="${m%.mmd}.drawio"
  if [ ! -f "$d" ] || [ "$m" -nt "$d" ]; then drawio -x -f xml -o "$d" "$m" 2>/dev/null | grep -- '->' || true; fi
done
for d in "$SRC"/*.drawio; do
  b=$(basename "$d" .drawio); p="$OUT/$b.drawio.png"
  if [ ! -f "$p" ] || [ "$d" -nt "$p" ]; then L=""; case "$b" in p1-thu-tu-chuong|p1-chuoi-bien-dich|p1-su-kien-nut|p3-quy-trinh) L="--layout verticalFlow";; esac; drawio -x -f png -e -b 10 -s 2 $L -o "$p" "$d" 2>/dev/null | grep -- '->' || true; fi
done
