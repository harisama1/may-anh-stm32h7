# 00 – Yêu cầu dự án máy ảnh STM32H7 (bản chốt sau audit 2026-11-28)

> Trạng thái: **chờ bạn duyệt**. Mọi số có nhãn **ASSUME** là ước lượng, phải đo hoặc tra datasheet để xác nhận.
> Mọi mục **[CHƯA KIỂM]** là thông tin nhớ từ trước, chưa tra datasheet. Khi có PDF thì thay bằng trích dẫn trang.

## 1. Mục tiêu

Tự thiết kế một máy ảnh số, phần điện tử và firmware, **chưa làm cơ khí**. Mục đích trước mắt là tự học HW + FW,
sau đó tiến tới một sản phẩm dùng thật. Kết quả công bố public trên GitHub.

## 2. Các phase

| Phase | Nội dung | Thời gian |
|---|---|---|
| **P1 – Module** | Board dev FK STM32H750VBT6 V1.1 + các module rời. Viết firmware nền và điều khiển máy ảnh | Tuần 1–10, song song với P2 |
| **P2 – PCB** | Board riêng dùng STM32H7 (chip chốt lại ở Phase 2: H723ZG hoặc H750ZB) + SDRAM, chạy lại firmware của P1 | Tuần 1–11, đồng bộ với P1 qua các gate |
| **P3 – Xử lý ảnh / AI** | AE/AWB/AF tự viết, bộ lọc, nhận diện cảnh, phát hiện khuôn mặt | **Sau** khi PCB và firmware nền chạy |
| **P4 – STM32N6** | Bản v2: Cortex-M55 + NPU + ISP + MIPI CSI-2 + H.264. Dev kit trước, PCB sau | Sau P3 |

**Thời gian: không giới hạn** (chốt 2026-11-28). Bạn làm khi rảnh. Tiến độ tính theo **mốc (gate)**, không theo tuần.
Mỗi chương có ghi số giờ ước tính để bạn tự lên kế hoạch.

## 3. Yêu cầu chức năng (F)

| ID | Yêu cầu | Phase | Kiểm chứng |
|---|---|---|---|
| F1 | Chụp ảnh tĩnh **5 MP JPEG** (2592×1944) từ OV5640, lưu vào microSD với tên file tăng dần | P1, P2 | Mở file trên PC, đúng độ phân giải |
| F2 | Quay video **720p 30 fps MJPEG**, lưu vào thẻ ở dạng file AVI phát được trên PC | P1 (thử), P2 (đạt) | Phát bằng VLC; đếm frame rơi |
| F3 | Màn hình ngắm (preview) trên **LCD 8080 8-bit qua FMC** | P1, P2 | Đo fps preview |
| F4 | Nút bấm: chụp, đổi chế độ, lên, xuống, nguồn. Có máy trạng thái và menu đơn giản | P1, P2 | Bảng test từng trạng thái |
| F5 | **USB-C**: sạc pin + nạp firmware + truyền ảnh (USB MSC: máy tính hoặc điện thoại OTG thấy thẻ như ổ đĩa) | P2 (P1 thử MSC) | Copy file trên Windows/Linux/Android |
| F6 | **Bootloader tự viết**: cập nhật firmware qua USB (DFU hoặc CDC) và từ file trên thẻ SD. Có CRC, app lỗi thì không nhảy vào | P1, P2 | Bảng test: file hỏng, rút điện giữa chừng |
| F7 | Hiển thị % pin và chế độ, cảnh báo khi pin yếu | P2 | So với số đo đồng hồ |
| F8 | Không cần ST-Link với người dùng cuối (ST-Link chỉ để phát triển) | P2 | Nạp bằng USB trên máy sạch |
| F9 | *(Mở rộng sau)* Secure boot: kiểm chữ ký firmware (ECDSA bằng phần mềm; H750 có khối HASH tăng tốc SHA-256), chống hạ phiên bản, RDP | Sau P2 | — |
| F10 | *(P3)* AE/AWB/AF tự viết, bộ lọc, nhận diện cảnh, phát hiện khuôn mặt | P3 | — |

## 4. Yêu cầu phi chức năng (NF)

| ID | Yêu cầu | Số mục tiêu | Ghi chú |
|---|---|---|---|
| NF1 | Thời lượng quay liên tục | **≥ 2 h** với LiPo 1S | Dung lượng pin chốt ở gate G2 từ số đo dòng P1 |
| NF2 | Độ trễ chụp (bấm nút → bắt đầu ghi frame) | ≤ 300 ms (ASSUME) | P1 đo bằng logic analyzer |
| NF3 | Tốc độ ghi thẻ cần đạt | ≥ 4 MB/s liên tục, chịu được thẻ dừng ghi ~250 ms | Spec SD: tra Physical Layer Simplified Spec |
| NF4 | Linh kiện | Mua được ở VN (CXT trước), chân hàn tay được (0603 HandSolder, LQFP) | Linh kiện không có ở VN phải gắn cờ |
| NF5 | Bằng chứng thiết kế | Chỉ datasheet, app note, board tham chiếu **của hãng** | Mạch hobby chỉ làm bài tập tìm lỗi |
| NF6 | Tái lập được | Repo public: firmware, KiCad, báo cáo, số đo thô | — |

## 5. Kiến trúc đã chốt

![Hình 1 – Kiến trúc phần cứng đã chốt](img/yc-kien-truc.drawio.png)

| Quyết định | Lý do | Nguồn chứng cứ cần tra |
|---|---|---|
| **Board dev: STM32H750VBT6** (board FANKE FK STM32H750VBT6 V1.1, bạn đã có) | Chip thật trên board đã mua. 480 MHz, 1 MB RAM, JPEG codec + crypto phần cứng, nhưng **flash trong chỉ 128 KB** nên chương trình chính chạy từ flash QSPI | DS STM32H750VB, RM0433 |
| **Chip cho PCB: chốt ở Phase 2** | H723ZG (1 MB flash, LQFP144, như kế hoạch cũ) hoặc H750ZB (giống board dev, firmware mang sang dễ). H750**VB** (LQFP100) không đủ chân cho SDRAM + DCMI + LCD 8080 | RM0468 / RM0433 |
| **SDRAM 16-bit** (ví dụ W9825G6KH, 32 MB) | Đệm 720p (≈ 4 MB/s × 0.25 s ≈ 1 MB) + ảnh 5 MP (300–900 KB, ASSUME) + P3 AI vượt RAM trong (~564 KB [CHƯA KIỂM]) | AN4891, RM0433/RM0468 (FMC), board tham chiếu ST có SDRAM |
| **OV5640 tự nén JPEG** | H7 chỉ DMA dữ liệu JPEG, không cần codec cứng. Preview dùng chế độ YUV/RGB độ phân giải thấp (**đổi chế độ cảm biến** giữa preview và chụp; đây là bài toán thiết kế chính của P1) | DS OV5640 |
| **LCD 8080 qua FMC** | LCD có GRAM riêng, MCU không cần giữ framebuffer | DS ILI9341 / ST7789 |
| **USB-C có dây** (không radio) | Đơn giản, dùng chung cho sạc, nạp FW, MSC | RM0433 (OTG) |
| **PCB 4 lớp** | SDRAM 100 MHz+ và DCMI cần mặt GND liền | AN về layout SDRAM của ST |
| **Toolchain**: CubeMX + CMake + arm-none-eabi-gcc + VS Code, debug qua ST-Link | Kiểm soát được linker script, cần cho bootloader | — |

## 6. Phần cứng Phase 1

### Đã có
- Board dev FANKE **FK STM32H750VBT6 V1.1** (chip STM32H750VBT6, LQFP100, 128 KB flash trong)
- ST-Link V2
- Thẻ microSD **Kingston 32 GB** (loại bán kèm Raspberry Pi; kiểm ký hiệu U1/V10 in trên thẻ)

### Board dev: cần xác nhận bằng schematic (xin shop) và bằng mắt

| Hạng mục | Vì sao quan trọng |
|---|---|
| Chân SWD (PA13/PA14) ra header nào | Debug bằng ST-Link (Ch.00 L0.3) |
| **Nút hoặc chân BOOT0** | Vào ROM bootloader để nạp qua USB/UART (lộ trình bootloader, chặng 3) |
| **Chip flash QSPI**: loại, dung lượng, chân nối | Trên H750, chương trình chính chạy từ đây (Ch.02 L2.7, Ch.13 §2.2) |
| Đầu nối camera: có không, pinout 24 chân có khớp OV5640 không, có LDO cho camera không | Chọn module OV5640 đúng (BOM) |
| Đầu nối LCD (SPI hay song song), khe microSD (SDMMC hay SPI) | Ch.07, Ch.08 |
| Cổng USB-C nối vào khối USB nào (PA11/PA12 = OTG_FS) | Ch.12, nạp USB DFU |
| Thạch anh HSE bao nhiêu MHz, có thạch anh 32.768 kHz không | Ch.03; USB DFU của ROM bootloader có thể cần HSE (AN2606) |
| Mã revision chip (in trên vỏ) | Revision V chạy 480 MHz, revision Y chỉ 400 MHz (Ch.03) |

### Danh sách mua thêm

BOM chi tiết có giá, link mua và thứ tự mua: phụ lục cuối tài liệu Phase 1 (`docs/phase1/17_bom_phase1.md`).
**Phase 1 chỉ dùng module**, không hàn chip dán.

| # | Món | Để làm gì | Bắt buộc? |
|---|---|---|---|
| 1 | Module **OV5640 24 pin, bản AF** (có motor lấy nét), **đúng pinout FPC của board** | F1–F3; bản AF để P3 tự viết thuật toán AF | Bắt buộc |
| 2 | LCD **ILI9341 2.4–2.8" giao tiếp song song 8080** (8/16-bit) | F3, thử FMC giống PCB | Bắt buộc |
| 3 | **Logic analyzer** 8 kênh 24 MHz + PulseView | Đo XCLK/PCLK/VSYNC, độ trễ chụp, thời gian ghi SD | Bắt buộc |
| 4 | **Module đo dòng INA226** (hoặc INA219) | Đo dòng từng chế độ → gate G2 (chọn pin) | Bắt buộc |
| 5 | Adapter **USB-UART** (CP2102/CH340) | Log, thử bootloader UART của ROM | Bắt buộc |
| 6 | Dây Dupont cái-cái ngắn (≤ 10 cm), breadboard | Nối LCD 8080, nút, INA226 | Bắt buộc |
| 7 | 5 nút nhấn 6×6 + điện trở | F4 | Bắt buộc |
| 8 | Pin LiPo 1S ~2000 mAh + module sạc có bảo vệ | Đo thời lượng thật ở P1 | Nên có |
| 9 | Đầu chuyển SWD hoặc kim/pogo pin | Chỉ khi SWD là pad chứ không có header | Tuỳ câu trả lời shop |
| 10 | Thẻ SD dự phòng U3/V30 | So sánh độ trễ ghi giữa 2 loại thẻ | Nên có |

**Giới hạn đã biết của P1:** board dev không có SDRAM. Video 720p ở P1 chỉ là **thử nghiệm với buffer nhỏ**, để đo
độ trễ ghi thẻ thật và kiểm lại công thức tính buffer. Đạt F2 đầy đủ là việc của P2.

## 7. Gate đồng bộ P1 → P2

| Gate | Thứ tự | P1 phải giao | P2 dùng để |
|---|---|---|---|
| G1 | 1 | Pin map đã chạy được (DCMI, SDMMC, FMC-LCD, USB, nút) | Bắt đầu schematic MCU |
| G2 | 2 | Bảng dòng đo được ở từng chế độ, histogram độ trễ ghi SD | Chọn pin, bộ nguồn, kích thước buffer/SDRAM |
| G3 | 3 | — | Review schematic (tự review + nhờ review) |
| G4 | 4 | Firmware nền ổn định | Đặt PCB |
| G5 | 5 | Firmware build cho PCB | Bring-up: firmware chạy trên PCB |

## 8. Điểm còn mở

| # | Câu hỏi | Ai/cách giải quyết | Hạn |
|---|---|---|---|
| O1 | Board FK STM32H750VBT6: SWD, nút BOOT0, flash QSPI (loại, dung lượng), đầu nối camera/LCD, khe SD ở đâu? | Hỏi shop / schematic FANKE | Trước khi mua |
| O2 | Pinout FPC camera ↔ module OV5640 | Hỏi shop, đối chiếu pinout trên schematic | Trước khi mua OV5640 |
| O3 | Thông số H750: RAM từng vùng, revision chip (400 hay 480 MHz), USB trên chân nào, chân DCMI/FMC/QUADSPI trên LQFP100 | Bạn tải **DS STM32H750VB** + **RM0433** vào `datasheets/`, đối chiếu và ghi trang | Tuần 1 |
| O4 | Dung lượng pin thật | Gate G2 | Tuần 4 |
| O5 | IC sạc, buck-boost, fuel gauge (mua được ở VN) | Chọn ở P2 tuần 3 từ datasheet của hãng | Tuần 3 |
| O6 | LQFP144 có đủ chân cho DCMI + SDRAM 16-bit + LCD 8080 + SDMMC + USB + OCTOSPI + nút không | Bài tập pin map ở P2 tuần 1–2 | G1 |
