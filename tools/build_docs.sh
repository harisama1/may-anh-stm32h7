#!/usr/bin/env bash
# Dựng lại 5 file .docx từ markdown (chạy sau khi sửa tài liệu hoặc hình). Chạy từ thư mục may_anh.
set -e
PY=~/tools/docvenv/bin/python; D=docs
b() { out=$1; shift; t=$1; shift; st=$1; shift; $PY tools/md2docx.py "$D/$out" "$t" "$st" "$@"; (cd $D && zip -d "$out" '*/' >/dev/null 2>&1 || true); }
P=$D/phase1; b MayAnh_Phase1_HuongDan.docx "Máy ảnh STM32H7" "Yêu cầu dự án + Phase 1: firmware trên module" \
  $D/00_yeu_cau.md $P/README.md $P/00_*.md $P/01_*.md $P/01b_*.md $(ls $P/0[2-9]_*.md $P/1[0-7]_*.md) $P/thuat_ngu.md
P=$D/phase2; b MayAnh_Phase2_PCB.docx "Máy ảnh STM32H7" "Phase 2: thiết kế PCB" $P/README.md $(ls $P/[0-9][0-9]_*.md)
P=$D/phase3; b MayAnh_Phase3_XuLyAnh_AI.docx "Máy ảnh STM32H7" "Phase 3: xử lý ảnh và AI" $P/README.md $(ls $P/[0-9][0-9]_*.md)
P=$D/phase4; b MayAnh_Phase4_STM32N6.docx "Máy ảnh v2 STM32N6" "Phase 4: ISP, MIPI, NPU, H.264" $P/README.md $(ls $P/[0-9][0-9]_*.md)
P=$D/bao_cao; b MayAnh_HuongDan_BaoCao.docx "Máy ảnh STM32H7" "Hướng dẫn viết báo cáo" $P/README.md $P/0*.md mau/nhat_ky_mau.md mau/bao_cao_khung.md
