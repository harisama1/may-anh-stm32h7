# Phase 4 – Máy ảnh v2 trên STM32N6: ISP phần cứng, MIPI CSI-2, NPU, H.264

> Phase 4 nâng cấp máy ảnh lên STM32N6, dòng MCU của ST có **bộ xử lý ảnh (ISP), giao tiếp camera MIPI CSI-2, bộ tăng
> tốc AI (NPU Neural-ART) và bộ mã hoá video H.264** [CHƯA KIỂM toàn bộ thông số, đối chiếu datasheet/RM khi tải về].
> Mục tiêu học: **so sánh có số đo** với những gì bạn đã tự làm trên H7 ở Phase 1–3, và học các kỹ thuật cấp SoC
> (Cortex-M55 + Helium, TrustZone, BGA, PCB 6 lớp).
>
> Phase 4 có hai tầng, giống Phase 1–2: **4A trên dev kit** (firmware), **4B PCB riêng** (phần cứng).

## 1. Mục lục

| # | Chương | Nội dung |
|---|---|---|
| 00 | [00_vi_sao_stm32n6.md](00_vi_sao_stm32n6.md) | So sánh H7 vs N6 bằng số đo Phase 1–3, chọn dev kit, tài liệu cần tải |
| 01 | [01_cortex_m55_bo_nho_boot.md](01_cortex_m55_bo_nho_boot.md) | Cortex-M55, Helium, bản đồ bộ nhớ, boot từ flash ngoài, môi trường phát triển |
| 02 | [02_port_firmware.md](02_port_firmware.md) | Chuyển firmware Phase 1 sang N6: lớp trừu tượng phần cứng, cái giữ, cái viết lại |
| 03 | [03_mipi_csi_va_isp.md](03_mipi_csi_va_isp.md) | MIPI CSI-2, cảm biến mới, ISP phần cứng, 3A: so với thuật toán Phase 3 |
| 04 | [04_video_h264_mp4.md](04_video_h264_mp4.md) | Mã hoá H.264 phần cứng, điều khiển bitrate, MP4 chịu mất điện, băng thông thẻ |
| 05 | [05_npu_neural_art.md](05_npu_neural_art.md) | Triển khai mô hình Phase 3 lên NPU, so sánh tốc độ/năng lượng với H7 |
| 06 | [06_bao_mat_trustzone.md](06_bao_mat_trustzone.md) | TrustZone-M, chuỗi secure boot của ST, nâng cấp bootloader Phase 1 |
| 07 | [07_pcb_stm32n6.md](07_pcb_stm32n6.md) | PCB cho N6: SoM hay chip-down, BGA, 6 lớp, nguồn nhiều rail, MIPI, PCBA |
| 08 | [08_capstone_phase4.md](08_capstone_phase4.md) | Bài tập lớn: máy ảnh v2 + bảng so sánh H7 vs N6 |

## 2. Điều kiện bắt đầu
- Đã xong Phase 3 capstone (có số đo để so sánh). Nếu muốn, có thể bắt đầu Ch.00–01 sớm (chỉ đọc và thử dev kit).
- Có dev kit STM32N6 (Ch.00 L0.2).

## 3. Lưu ý quan trọng
- STM32N6 là dòng **mới** (ra mắt cuối 2024 [CHƯA KIỂM]). Tài liệu, ví dụ, thư viện còn thay đổi. Luôn ghi **phiên bản**
  tài liệu/phần mềm đã dùng vào nhật ký.
- Hàng ở Việt Nam có thể khó tìm: kiểm CXT, các nhà phân phối ST (Mouser/DigiKey giao VN), trước khi lên kế hoạch.
- Thời gian: không giới hạn. Ước tính lõi ~200 h (4A ~100 h, 4B ~100 h), rộng thêm ~150 h.
