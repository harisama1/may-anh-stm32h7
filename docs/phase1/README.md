# Phase 1 – Firmware trên module: từ nguyên lý đến nâng cao

> Dự án đặt **học thuật lên trên hết**. Mỗi chương không chỉ chỉ ra cách làm cho máy ảnh, mà liệt kê **mọi cách
> hợp lý** để giải cùng một bài toán, bắt bạn **chạy thử từng cách, đo, và giải thích vì sao kết quả như vậy**.
> Cách không hợp với máy ảnh vẫn được học, vì nó có thể là cách đúng cho dự án khác.
>
> Yêu cầu và quyết định của dự án nằm ở [../00_yeu_cau.md](../00_yeu_cau.md). Tài liệu này không lặp lại.

## 1. Mục lục

| # | Chương | Chủ đề chính | Đường lõi (cho gate) |
|---|---|---|---|
| 00 | [00_board_va_moi_truong.md](00_board_va_moi_truong.md) | Hiểu board FK STM32H750VBT6, lập pin map, dụng cụ đo, nhật ký | L0.1–L0.4 |
| 01 | [01_toolchain_build.md](01_toolchain_build.md) | Biên dịch, liên kết, startup, linker script, HAL/LL/thanh ghi | L1.1, L1.2 |
| 01b | [01b_ngon_ngu_c_cho_embedded.md](01b_ngon_ngu_c_cho_embedded.md) | volatile, thứ tự byte, căn lề, bẫy số nguyên, float vs fixed-point | L1b.1–L1b.3 |
| 02 | [02_cortex_m7_bo_nho_cache_mpu.md](02_cortex_m7_bo_nho_cache_mpu.md) | Bản đồ bộ nhớ, bus matrix, cache, MPU, TCM, ai truy cập được đâu, flash ngoài QUADSPI | L2.1–L2.3, L2.7 |
| 03 | [03_clock_debug_fault.md](03_clock_debug_fault.md) | Cây clock, khởi động, các kênh debug, phân tích HardFault, đồng hồ RTC | L3.1, L3.3, L3.6 |
| 04 | [04_gpio_ngat_nut_bam.md](04_gpio_ngat_nut_bam.md) | GPIO, EXTI, timer, 7 cách chống dội phím, sự kiện nút | L4.1, L4.3 |
| 05 | [05_cam_bien_ov5640_sccb.md](05_cam_bien_ov5640_sccb.md) | Cảm biến ảnh, nguồn & XCLK, SCCB/I2C 5 cách, test pattern | L5.1, L5.2, L5.4, L5.5 |
| 06 | [06_dcmi_dma.md](06_dcmi_dma.md) | DVP, DCMI, DMA/MDMA, 9 cách lấy frame | L6.1, L6.2, L6.4, L6.5 |
| 07 | [07_hien_thi_lcd.md](07_hien_thi_lcd.md) | LCD 8080 qua FMC, SPI, chuyển màu, scale, đồ hoạ | L7.1–L7.4 |
| 08 | [08_the_sd_fatfs.md](08_the_sd_fatfs.md) | Giao thức SD, SPI vs SDMMC, FatFs, độ trễ ghi, filesystem | L8.2–L8.5 |
| 09 | [09_kien_truc_phan_mem.md](09_kien_truc_phan_mem.md) | Superloop → scheduler → active object → RTOS; luồng dữ liệu | L9.1, L9.4 |
| 10 | [10_chup_anh_jpeg.md](10_chup_anh_jpeg.md) | Chế độ preview/capture, cấu trúc JPEG, EXIF, tự viết encoder | L10.1–L10.3 |
| 11 | [11_quay_video_avi.md](11_quay_video_avi.md) | MJPEG, AVI/RIFF, tính buffer, điều khiển bitrate | L11.1–L11.3 |
| 12 | [12_usb.md](12_usb.md) | USB từ gói tin đến class: CDC, MSC, DFU, UVC, composite | L12.1, L12.3 |
| 13 | [13_bootloader.md](13_bootloader.md) | Boot của H7, 7 cách nạp, A/B, rollback, tới secure boot | L13.1–L13.6 |
| 13a | [13a_lo_trinh_bootloader_nguoi_moi.md](13a_lo_trinh_bootloader_nguoi_moi.md) | **Lộ trình cho người mới**: công cụ, video, cách đọc tài liệu, 18 câu hỏi, nạp qua USB/UART | Chặng 0–3 |
| 14 | [14_nguon_va_do_dong.md](14_nguon_va_do_dong.md) | Đo dòng, chế độ năng lượng, ADC đo pin/nhiệt độ, ước lượng pin → gate G2 | L14.1–L14.4, L14.6 |
| 15 | [15_tin_cay_va_kiem_thu.md](15_tin_cay_va_kiem_thu.md) | Watchdog, xử lý lỗi, unit test trên PC, HIL, CI | L15.1, L15.4 |
| 16 | [16_capstone_phase1.md](16_capstone_phase1.md) | Bài tập lớn: firmware máy ảnh v0.1 + thang kiểm chứng | Toàn bộ |
| — | [thuat_ngu.md](thuat_ngu.md) | **Bảng thuật ngữ Anh → Việt**: gặp từ lạ thì tra ở đây | — |

### Thứ tự học (chương nào cần chương nào)

![Thứ tự học các chương Phase 1](../img/p1-thu-tu-chuong.drawio.png)

## 2. Hai đường đi và thứ tự làm

Không giới hạn thời gian (chốt 2026-11-28). Bạn làm khi rảnh; tiến độ đo bằng **gate**, không bằng tuần.

- **Đường lõi**: các lab ghi ở cột phải bảng mục lục (trong chương cũng đánh dấu "lõi"). Làm đủ đường lõi tới đâu thì
  Phase 2 mới có số liệu để đi tiếp tới đó.
- **Đường rộng**: mọi lab còn lại, gồm các cách không chọn cho máy ảnh ([DỰ ÁN KHÁC]). Làm xen kẽ hoặc sau.

| Thứ tự | Làm các chương (đường lõi) | Mở gate cho Phase 2 |
|---|---|---|
| 1 | 00, 01, 01b, 02, 03 | — |
| 2 | 04, 05, 06 (tới L6.2) | **G1**: pin map đã chạy được |
| 3 | 06 (còn lại), 07, 08 | — |
| 4 | 08 (đo độ trễ thẻ), 14 (đo dòng) | **G2**: bảng dòng + histogram độ trễ ghi thẻ |
| 5 | 09, 10, 11, 12 | **G4**: firmware nền ổn định |
| 6 | 13, 15, 16 | **G5**: firmware build được cho PCB |

(G3 là review schematic của Phase 2, không cần lab nào của Phase 1.)

Giờ ước tính (để tự lên kế hoạch, sẽ chỉnh theo tốc độ thật của bạn): đường lõi Ch.00–15 khoảng 130 h, bài tập lớn
Ch.16 khoảng 25 h, đường rộng thêm khoảng 200 h. Riêng phần cần cho gate G2 (Ch.00–08 và 14) khoảng 80 h.

## 3. Cấu trúc một chương

Mọi chương dùng cùng khuôn sau, để bạn biết đang ở đâu:

0. **Khung đầu chương**: vì sao cần cho máy ảnh, cần học chương nào trước, thời gian ước tính, kết quả bàn giao.
1. **Mục tiêu**: học xong bạn làm được gì, giải thích được gì.
2. **Nguyên lý**: cơ chế bên dưới. Đây là phần để "làm chủ", đọc kỹ.
3. **Các cách giải**: bảng so sánh. Mỗi cách có nguyên lý, ưu, nhược, và khi nào nên dùng (kể cả cho dự án khác).
4. **Chọn cho dự án**: cách hợp lý nhất cho máy ảnh, và **vì sao**, dựa trên số đo chứ không dựa trên cảm tính.
5. **Lab**: chạy thử **từng cách**. Mỗi lab có bước làm, gợi ý, **số phải đo** và **tiêu chí đạt**.
6. **Nâng cao**: các chủ đề sâu hơn.
7. **Tự kiểm tra**: câu hỏi kiểu "chuyện gì xảy ra nếu…", trả lời bằng cơ chế, không phải học thuộc.
   Tài liệu **không kèm đáp án**, để bạn phải tự suy luận. Viết câu trả lời vào nhật ký rồi gửi tôi: tôi sẽ chấm từng
   câu, chỉ chỗ sai và hỏi tiếp cho tới khi bạn nắm được cơ chế.
8. **Tài liệu**: tài liệu của hãng/tiêu chuẩn để tra, và từ khoá video.

## 4. Quy ước

| Nhãn | Nghĩa | Bạn phải làm |
|---|---|---|
| **[CHƯA KIỂM]** | Còn ít chỗ: thông tin chưa chắc, phải đối chiếu tài liệu | Tra tài liệu, sửa nếu sai, ghi số trang vào nhật ký |
| **[ASSUME]** | Ước lượng để tính trước | Đo thật, thay số |
| **[DỰ ÁN KHÁC]** | Cách không dùng cho máy ảnh nhưng đáng học | Làm ở đường rộng |
| **⚑ Bẫy** | Lỗi hay gặp, thường mất nhiều giờ | Đọc trước khi làm |

**"Lab" = bài thực hành.** Mỗi lab đánh số theo chương (L6.2 = chương 6, bài 2).

**Hướng dẫn, không phải lời giải.** Tài liệu cho bạn bước, tên thanh ghi, công thức, câu hỏi gợi mở. Code thì bạn
tự viết. Khi kẹt quá 2 giờ ở một lab, ghi lại đã thử những gì vào nhật ký rồi hỏi. Tôi sẽ gợi ý tiếp, không đưa code
hoàn chỉnh.

**Số trang tài liệu.** Các thông số trong tài liệu này viết theo đặc tính đã biết của họ STM32H7 và các linh kiện, nhưng
**chưa ghi số trang** vì lúc viết chưa có PDF trong máy. Khi đọc mỗi chương, bạn mở tài liệu ở mục được nêu, đối chiếu,
và ghi trang vào nhật ký. Thấy chỗ nào sai thì báo để sửa tài liệu.

**Bằng chứng.** Thông số kỹ thuật chỉ lấy từ datasheet, reference manual, application note của hãng (ST, OmniVision,
Ilitek, SD Association, USB-IF, Arm) hoặc tiêu chuẩn (ITU-T T.81 cho JPEG…). Blog và video dùng để **hiểu**, không dùng
làm **chứng cứ** cho một con số.

## 5. Tổ chức code đề xuất

```
phase1_module/
  fw/
    CMakeLists.txt          # một project, nhiều target
    cmake/                  # toolchain file arm-none-eabi
    common/                 # startup, linker script, board.h (pin map), log, dwt timing
    drivers/                # driver tự viết: ov5640, ili9341, sd, ...
    labs/
      l04_debounce/         # mỗi lab một thư mục, một target CMake
      l06_dcmi_snapshot/
      ...
    app/                    # firmware máy ảnh (capstone)
  tools/                    # script Python phía PC: xem frame, vẽ histogram, host bootloader
  nhat_ky/                  # nhật ký + số đo thô (CSV) + ảnh chụp logic analyzer
```

Mẹo: **mỗi cách giải là một biến build** (ví dụ `-DCAPTURE_METHOD=SNAPSHOT|DBM|BAND`). Như vậy so sánh chỉ là đổi
cờ, đo, ghi vào cùng một bảng.

## 6. Nhật ký và số đo (bắt buộc, phục vụ báo cáo)

Mỗi lab ghi một mục trong `nhat_ky/chXX.md` theo mẫu:

```
## L6.2 – DCMI double-buffer, QVGA RGB565
Ngày: ...        Commit: <git hash>       Cấu hình: SYSCLK=..., PCLK=..., cache=on
Mục đích: ...
Cách đo: DWT CYCCNT / logic analyzer kênh 0=VSYNC 1=GPIO debug / ...
Kết quả: (bảng, CSV ở nhat_ky/data/l6_2.csv, ảnh ở nhat_ky/img/l6_2_*.png)
So với dự đoán: dự đoán ..., đo ..., chênh vì ...
Bài học / bẫy gặp phải: ...
Trích dẫn: RM0433 §..., trang ...
```

Báo cáo cuối được dựng từ các mục này. **Số không có trong nhật ký coi như chưa đo.**

## 7. Bộ công cụ đo dùng xuyên suốt

| Công cụ | Dùng để | Chương |
|---|---|---|
| **DWT CYCCNT** (bộ đếm chu kỳ của Cortex-M7) | Đo thời gian đoạn code chính xác tới 1 chu kỳ | 02 trở đi |
| **GPIO debug + logic analyzer** | Đo thời gian giữa các sự kiện, nhìn tín hiệu DVP/SPI/I2C/SD | 04 trở đi |
| **INA226** | Dòng tiêu thụ theo chế độ | 14 |
| **Script Python ở PC** | Nhận frame qua UART/USB và hiển thị, vẽ histogram, mô phỏng buffer | 05 trở đi |
| **Wireshark + usbmon** | Bắt gói USB | 12 |

## 8. Tài liệu chung (tải về `datasheets/`)

Tên tài liệu đã biết, số trang để trống cho tới khi bạn mở PDF. Tải tay từ st.com, vì ST chặn tải tự động.

| Mã | Tên | Dùng ở chương |
|---|---|---|
| DS STM32H750 | Datasheet STM32H750xB | 00, 03, 14 |
| **RM0433** | Reference manual STM32H742, H743/753, H750 | Gần như mọi chương |
| **PM0253** | Programming manual Cortex-M7 cho STM32F7/H7 | 02, 03 |
| ES (errata) STM32H74x/75x | Errata sheet: lỗi silicon đã biết | Tất cả, **đọc trước khi debug lâu** |
| AN4891 | Kiến trúc hệ thống và hiệu năng STM32H72x/73x/74x/75x | 02, 06 |
| AN4839 | Cache L1 trên STM32F7/H7 | 02 |
| AN4838 | Quản lý MPU trên STM32 | 02 |
| AN5020 | Digital camera interface (DCMI) trên STM32 | 06 |
| AN2606 | Chế độ boot từ system memory | 13 |
| AN3155 / AN3156 | Giao thức bootloader USART / USB DFU | 13 |
| UM1734 | Thư viện USB device của STM32Cube | 12 |
| UM1721 | FatFs trên STM32Cube | 08 |
| OV5640 datasheet + Software/AF application note (OmniVision) | Cảm biến | 05, 10 |
| ILI9341 datasheet (Ilitek) | LCD controller | 07 |
| SD Physical Layer Simplified Specification (SD Association, tải miễn phí) | Giao thức thẻ SD | 08 |
| USB 2.0 spec + class specs CDC, MSC BOT, DFU 1.1, UVC (usb.org) | USB | 12 |
| ITU-T T.81 (JPEG), CIPA DC-008 (EXIF) | Định dạng ảnh | 10 |
| Microsoft AVI RIFF File Reference | Định dạng video | 11 |

## 9. Video (bạn học nhanh hơn qua video: xem trước, đọc tài liệu sau)

Tìm trên YouTube theo từ khoá. Các kênh dưới đây có loạt bài dài và hệ thống:

| Kênh / loạt | Từ khoá tìm | Hợp với chương |
|---|---|---|
| **Quantum Leaps – Miro Samek, "Modern Embedded Systems Programming"** | `Modern Embedded Systems Programming Samek` | 01, 02, 03, 04, 09 (rất nên xem trọn) |
| **STMicroelectronics – STM32H7 Online Training (MOOC/OLT)** | `STM32H7 OLT`, `STM32H7 online training DCMI` | Từng ngoại vi |
| **Controllers Tech** | `controllerstech STM32 SD card FatFs`, `controllerstech DCMI`, `controllerstech FMC LCD` | 06, 07, 08 (làm theo để hiểu, rồi tự viết lại) |
| **Phil's Lab** | `Phil's Lab STM32 firmware`, `Phil's Lab DSP STM32` | 01, 07 |
| **DigiKey – Introduction to RTOS** (đã xem phần FreeRTOS) | `Digi-Key Introduction to RTOS` | 09 |
| **Ben Eater – How does USB work** | `Ben Eater USB` | 12 |
| **Low Byte Productions – bootloader series** | `Low Byte Productions bootloader` | 13 |
| **Computerphile – JPEG DCT** | `Computerphile JPEG DCT` | 10 |
| **Jacob Sorber** | `Jacob Sorber linker`, `memory alignment` | 01, 02 |
