# Tài liệu hãng cho dự án máy ảnh

PDF trong thư mục này **không đưa lên GitHub** (bản quyền của hãng; `.gitignore` đã chặn `*.pdf`). File này ghi lại
có gì, phiên bản nào, lấy ở đâu, dùng cho phần nào.

**Chip đang dùng ở Phase 1:** STM32H750VBT6 trên board FANKE FK STM32H750VBT6 V1.1. Tài liệu H723 vẫn giữ lại vì Phase 2
có thể chọn H723 cho PCB.

## 1. Tài liệu của chip đang dùng (STM32H750)

| File | Tài liệu | Phiên bản | Dùng ở |
|---|---|---|---|
| `DS_STM32H750VB_Rev8.pdf` | Datasheet STM32H750VB/ZB/IB/XB (DS12556) | Rev 8, 335 trang | Chân, điện áp, tần số tối đa, chế độ boot (§3) |
| `RM0433_Rev9.pdf` | Reference manual STM32H742, H743/753, **H750** | Rev 9, 3329 trang | Gần như mọi chương: bộ nhớ, boot, RCC, DMA, DCMI, FMC, QUADSPI, USB… |

## 2. Bootloader (chung cho mọi STM32)

| File | Tài liệu | Phiên bản | Dùng ở |
|---|---|---|---|
| `AN2606_Rev71.pdf` | System memory boot mode | Rev 71, 584 trang | Lộ trình bootloader; **chương 63 STM32H74xxx/75xxx** (trang 342–347) |
| `AN3155_Rev22.pdf` | USART protocol used in the STM32 bootloader | Rev 22, 51 trang | Nạp qua UART |
| `AN3156_Rev19.pdf` | USB DFU protocol used in the STM32 bootloader | Rev 19, 24 trang | Nạp qua USB |

## 3. Linh kiện và chuẩn

| File | Tài liệu | Phiên bản | Dùng ở |
|---|---|---|---|
| `ILI9341_datasheet.pdf` | ILI9341 a-Si TFT LCD driver (Ilitek) | V1.13, 245 trang | Ch.07 |
| `ITU-T_T81_JPEG.pdf` | ITU-T T.81 (JPEG) | 1992, 186 trang | Ch.10 |
| `JFIF_1.02.pdf` | JPEG File Interchange Format | 1.02, 9 trang | Ch.10 |
| `Mastering_the_FreeRTOS_Kernel.pdf` | Mastering the FreeRTOS Real Time Kernel | V1.1.0, 304 trang | Ch.09 |

## 4. Giữ cho Phase 2 (nếu PCB chọn STM32H723)

| File | Tài liệu | Phiên bản |
|---|---|---|
| `DS_STM32H723ZG_Rev5.pdf` | Datasheet STM32H723xE/G | Rev 5, 237 trang |
| `RM0468_Rev3.pdf` | Reference manual STM32H723/733, H725/735, H730 | Rev 3, 3357 trang |

## 5. Còn thiếu (tải bằng trình duyệt, lưu vào đây, rồi chuyển dòng lên bảng trên)

| Ưu tiên | Tài liệu | Lấy ở đâu | Dùng ở |
|---|---|---|---|
| **1** | **Schematic board FK STM32H750VBT6 V1.1** + code mẫu | Xin shop / FANKE | Ch.00, lộ trình bootloader (BOOT0, UART, USB) |
| **1** | **Errata STM32H750** (errata sheet ghi trên trang sản phẩm) | st.com, trang STM32H750VB, tab Documentation | Mọi chương |
| 2 | **PM0253** Cortex-M7 programming manual | st.com | Ch.02, 03, bootloader cấp 2 |
| 2 | **AN4839** (cache), **AN4838** (MPU), **AN4891** (kiến trúc + hiệu năng H7) | st.com | Ch.02, 06 |
| 2 | **AN5020** (DCMI) | st.com | Ch.06 |
| 2 | **UM2237** STM32CubeProgrammer user manual | st.com | Lộ trình bootloader chặng 0, 3 |
| 2 | Datasheet **OV5640** + Software / AF application note | Xin người bán module (OmniVision không công bố công khai) | Ch.05, 10 |
| 2 | Datasheet chip **flash QSPI** trên board (đọc tên chip trên board/schematic) | Trang hãng chip flash (ví dụ Winbond) | Ch.02 L2.7, Ch.13 |
| 3 | **UM1734** (USB device library), **UM1721** (FatFs) | st.com | Ch.08, 12 |
| 3 | **SD Physical Layer Simplified Specification** | sdcard.org/downloads/pls (bấm đồng ý điều khoản) | Ch.08 |
| 3 | **UM10204** I2C-bus specification | nxp.com (tải bằng trình duyệt) | Ch.05 |
| 3 | USB 2.0 + class CDC, MSC, DFU, UVC | usb.org/documents | Ch.12 |
| 3 | Arm Cortex-M7 Devices Generic User Guide | developer.arm.com | Ch.01–03 |
