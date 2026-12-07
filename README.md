# Máy ảnh số tự thiết kế trên STM32H7 (v2: STM32N6)

Dự án tự học phần cứng + firmware: một máy ảnh chụp ảnh JPEG 5 MP và quay video 720p30 ra thẻ microSD,
dùng STM32H750 (Phase 1) + cảm biến OV5640. Mục tiêu là **học sâu nhất có thể**: mỗi bài toán liệt kê mọi cách làm hợp lý,
chạy thử, đo, rồi mới chọn cách hợp với máy ảnh.

## Trạng thái

| Phase | Nội dung | Trạng thái |
|---|---|---|
| Yêu cầu | Audit yêu cầu, chốt kiến trúc | Xong |
| Phase 1 | Firmware trên module (board FK STM32H750VBT6 + module camera, LCD, thẻ SD) | Hướng dẫn xong, BOM xong, chưa bắt đầu làm |
| Phase 2 | PCB riêng: STM32H723 + SDRAM, 4 lớp | Hướng dẫn xong |
| Phase 3 | Xử lý ảnh và AI: AE/AWB/AF tự viết, bộ lọc, nhận diện cảnh, khuôn mặt | Hướng dẫn xong |
| Phase 4 | Máy ảnh v2 trên STM32N6: ISP, MIPI CSI-2, NPU, H.264 | Hướng dẫn xong |

## Tài liệu

| File Word | Nguồn markdown |
|---|---|
| [MayAnh_Phase1_HuongDan.docx](docs/MayAnh_Phase1_HuongDan.docx): yêu cầu + Phase 1 + BOM | [docs/00_yeu_cau.md](docs/00_yeu_cau.md), [docs/phase1/](docs/phase1/) |
| [MayAnh_Phase2_PCB.docx](docs/MayAnh_Phase2_PCB.docx) | [docs/phase2/](docs/phase2/) |
| [MayAnh_Phase3_XuLyAnh_AI.docx](docs/MayAnh_Phase3_XuLyAnh_AI.docx) | [docs/phase3/](docs/phase3/) |
| [MayAnh_Phase4_STM32N6.docx](docs/MayAnh_Phase4_STM32N6.docx) | [docs/phase4/](docs/phase4/) |
| [MayAnh_HuongDan_BaoCao.docx](docs/MayAnh_HuongDan_BaoCao.docx): cách viết báo cáo | [docs/bao_cao/](docs/bao_cao/) |

BOM Phase 1: [docs/phase1/17_bom_phase1.md](docs/phase1/17_bom_phase1.md) (bản CSV: [phase1_module/BOM_phase1.csv](phase1_module/BOM_phase1.csv)).

## Cấu trúc thư mục

```
docs/          tài liệu hướng dẫn (markdown là nguồn, .docx sinh tự động)
docs/img/      hình draw.io (.drawio.png mở lại sửa được bằng draw.io); nguồn trong docs/img/drawio/
mau/           mẫu: nhật ký lab, bảng số đo, pin map, khung báo cáo
phase1_module/ firmware + nhật ký Phase 1 (đang trống)
tools/         script dựng hình, dựng .docx, sinh BOM, tra giá linh kiện
datasheets/    tài liệu hãng (không đưa lên repo vì bản quyền; xem danh sách trong tài liệu)
```

## Dựng lại tài liệu

```
bash tools/build_diagrams.sh   # cần draw.io desktop (CLI `drawio`)
python3 tools/gen_bom_phase1.py
bash tools/build_docs.sh       # cần python-docx + markdown-it-py
```

## Lưu ý

- Các thông số kỹ thuật trong tài liệu chưa ghi số trang tài liệu hãng. Người làm đối chiếu khi đọc từng chương.
- Datasheet, reference manual, application note thuộc bản quyền của hãng nên không có trong repo.
- Giá trong BOM là giá bán lẻ tại Việt Nam ở ngày tra ghi trong BOM.

## Quy tắc làm việc với AI agent

Repo này là dự án học, áp dụng bộ luật [learning-rules](https://github.com/harisama1/learning-rules)
(bản sao: [.rules/RULES.md](.rules/RULES.md)) và luật riêng [LOCAL_RULES.md](LOCAL_RULES.md).
Tiến độ: [PROGRESS.md](PROGRESS.md) · Kế hoạch: [PLAN.md](PLAN.md) · Lỗi đã sửa: [ERRATA.md](ERRATA.md).
