# Plan — phases → milestones → tasks

Created on GitHub on 2026-12-07 from the chapter files by `tools/gen_plan.py` + `tools/create_issues.py`
(RULES.md R8). **GitHub Issues are the source of truth**; this file is a generated index
(`python3 tools/render_plan.py`).

- One **study** ticket per chapter, one **build** ticket per lab, plus setup, capstone and report tickets.
- `path:core` labs open the gates; `path:breadth` labs sit in each phase's Breadth milestone and can be done
  any time after the chapter's study ticket.
Totals: 30 milestones, 363 issues.

- Phase order: Phase 2 starts once Phase 1 reaches G1/G2 data (see docs/phase2/README.md).

## Phase 1

### [P1-M0 Setup & baseline](https://github.com/harisama1/may-anh-stm32h7/milestone/1)

Environment, missing documents, verify [CHƯA KIỂM], buy parts. (Placement check #1 retired by RULES v1.3.)

| # | Type | Task |
|---|---|---|
| [#2](https://github.com/harisama1/may-anh-stm32h7/issues/2) | build | P1 Complete the environment table (R9.3) |
| [#3](https://github.com/harisama1/may-anh-stm32h7/issues/3) | study | P1 Collect missing documents into datasheets/ |
| [#4](https://github.com/harisama1/may-anh-stm32h7/issues/4) | build | P1 Verify remaining [CHƯA KIỂM] facts in Phase 1 (L3) |
| [#5](https://github.com/harisama1/may-anh-stm32h7/issues/5) | build | P1 Buy and check Phase 1 parts (BOM) |

### [P1-F Foundations from zero](https://github.com/harisama1/may-anh-stm32h7/milestone/30)

Reading units for absolute basics (RULES.md R14.5–R14.9): electronics, numbers, C, MCU model, GPIO, build, clocks, UART. Each unit: one concept, ≤30 min, beginner source then vendor pages, then scenario questions and a small task. Required before P1-M1.

| # | Type | Task |
|---|---|---|
| [#350](https://github.com/harisama1/may-anh-stm32h7/issues/350) | read | P1 F1 – Voltage, current, resistance and Ohm's law |
| [#351](https://github.com/harisama1/may-anh-stm32h7/issues/351) | read | P1 F2 – Diodes and LEDs; LED wired active-high vs active-low |
| [#352](https://github.com/harisama1/may-anh-stm32h7/issues/352) | read | P1 F3 – Digital logic levels, pull-up and pull-down resistors, buttons |
| [#353](https://github.com/harisama1/may-anh-stm32h7/issues/353) | read | P1 F4 – Reading a schematic; continuity test with a multimeter |
| [#354](https://github.com/harisama1/may-anh-stm32h7/issues/354) | read | P1 F5 – Binary, hexadecimal, bits, bytes and 32-bit words |
| [#355](https://github.com/harisama1/may-anh-stm32h7/issues/355) | read | P1 F6 – C data types and fixed-width integers (uint8_t, uint32_t) |
| [#356](https://github.com/harisama1/may-anh-stm32h7/issues/356) | read | P1 F7 – Bitwise operators; set, clear, toggle and read a bit field |
| [#357](https://github.com/harisama1/may-anh-stm32h7/issues/357) | read | P1 F8 – Pointers and addresses |
| [#358](https://github.com/harisama1/may-anh-stm32h7/issues/358) | read | P1 F9 – Structs and pointers to structs (how CMSIS GPIOA->ODR works) |
| [#359](https://github.com/harisama1/may-anh-stm32h7/issues/359) | read | P1 F10 – volatile and compiler optimisation |
| [#360](https://github.com/harisama1/may-anh-stm32h7/issues/360) | read | P1 F11 – What a microcontroller is; memory map; memory-mapped registers |
| [#361](https://github.com/harisama1/may-anh-stm32h7/issues/361) | read | P1 F12 – GPIO: input/output modes and the MODER, ODR, BSRR registers |
| [#362](https://github.com/harisama1/may-anh-stm32h7/issues/362) | read | P1 F13 – From source to running program: compile, link, .elf and .bin, linker script |
| [#363](https://github.com/harisama1/may-anh-stm32h7/issues/363) | read | P1 F14 – Clocks: internal RC, crystal, PLL; why a peripheral needs its clock enabled |
| [#364](https://github.com/harisama1/may-anh-stm32h7/issues/364) | read | P1 F15 – UART: asynchronous serial, baud rate, 8N1, TX/RX crossing |

### [P1-M1 Foundations (Ch.00–03, bootloader B0–B3)](https://github.com/harisama1/may-anh-stm32h7/milestone/2)

Toolchain, C for embedded, memory/cache/MPU, clocks/debug; flash over ST-Link, UART ROM and USB DFU.

| # | Type | Task |
|---|---|---|
| [#6](https://github.com/harisama1/may-anh-stm32h7/issues/6) | study | P1 Ch.00 – Hiểu board FK STM32H750VBT6, lập pin map, chuẩn bị môi trường |
| [#7](https://github.com/harisama1/may-anh-stm32h7/issues/7) | build | P1 L0.1 – Thu thập tài liệu board |
| [#8](https://github.com/harisama1/may-anh-stm32h7/issues/8) | build | P1 L0.2 – Lập bảng pin map |
| [#9](https://github.com/harisama1/may-anh-stm32h7/issues/9) | build | P1 L0.3 – Kiểm tra SWD và nguồn |
| [#10](https://github.com/harisama1/may-anh-stm32h7/issues/10) | build | P1 L0.4 – Logic analyzer |
| [#11](https://github.com/harisama1/may-anh-stm32h7/issues/11) | study | P1 Ch.01 – Toolchain: từ mã nguồn đến chương trình chạy trên chip |
| [#12](https://github.com/harisama1/may-anh-stm32h7/issues/12) | build | P1 L1.1 – Blink theo cách A, rồi B (lõi) |
| [#13](https://github.com/harisama1/may-anh-stm32h7/issues/13) | build | P1 L1.2 – Đọc map file (lõi) |
| [#19](https://github.com/harisama1/may-anh-stm32h7/issues/19) | study | P1 Ch.01b – Ngôn ngữ C cho embedded: những chỗ C "cắn" người làm phần cứng |
| [#20](https://github.com/harisama1/may-anh-stm32h7/issues/20) | build | P1 L1b.1 – Thứ tự byte và padding (lõi) |
| [#21](https://github.com/harisama1/may-anh-stm32h7/issues/21) | build | P1 L1b.2 – Bẫy số nguyên (lõi) |
| [#22](https://github.com/harisama1/may-anh-stm32h7/issues/22) | build | P1 L1b.3 – float vs double vs fixed-point (lõi) |
| [#26](https://github.com/harisama1/may-anh-stm32h7/issues/26) | study | P1 Ch.02 – Cortex-M7: bản đồ bộ nhớ, bus matrix, cache, MPU, TCM |
| [#27](https://github.com/harisama1/may-anh-stm32h7/issues/27) | build | P1 L2.1 – Benchmark bộ nhớ (lõi) |
| [#28](https://github.com/harisama1/may-anh-stm32h7/issues/28) | build | P1 L2.2 – Tái hiện lỗi cache rồi sửa bằng 5 cách (lõi) |
| [#29](https://github.com/harisama1/may-anh-stm32h7/issues/29) | build | P1 L2.3 – MPU: stack guard và chống thực thi (lõi) |
| [#33](https://github.com/harisama1/may-anh-stm32h7/issues/33) | build | P1 L2.7 – Flash ngoài qua QUADSPI (lõi trên H750) |
| [#34](https://github.com/harisama1/may-anh-stm32h7/issues/34) | study | P1 Ch.03 – Clock, khởi động, kênh debug, phân tích lỗi (fault) |
| [#35](https://github.com/harisama1/may-anh-stm32h7/issues/35) | build | P1 L3.1 – Clock tay và đo bằng MCO (lõi) |
| [#37](https://github.com/harisama1/may-anh-stm32h7/issues/37) | build | P1 L3.3 – Fault handler đầy đủ (lõi) |
| [#40](https://github.com/harisama1/may-anh-stm32h7/issues/40) | build | P1 L3.6 – Đồng hồ thời gian thực (RTC), cần cho EXIF và tên file (lõi) |
| [#146](https://github.com/harisama1/may-anh-stm32h7/issues/146) | study | P1 Lộ trình học bootloader cho người mới bắt đầu |
| [#147](https://github.com/harisama1/may-anh-stm32h7/issues/147) | build | P1 B0 – Project đầu tiên: blink + UART |
| [#148](https://github.com/harisama1/may-anh-stm32h7/issues/148) | build | P1 B1 – Boot đọc từ đâu: đọc option byte bằng code |
| [#149](https://github.com/harisama1/may-anh-stm32h7/issues/149) | build | P1 B2 – Nói chuyện với ROM bootloader qua UART |
| [#150](https://github.com/harisama1/may-anh-stm32h7/issues/150) | build | P1 B3 – Nạp qua USB-C (DFU) |
| [#153](https://github.com/harisama1/may-anh-stm32h7/issues/153) | build | P1 Capstone M1: flash three ways from an empty folder (capstone) |

### [P1-M2 Gate G1: pin map proven (Ch.04–06a)](https://github.com/harisama1/may-anh-stm32h7/milestone/3)

GPIO/EXTI/timers, OV5640 over SCCB, first DCMI frames. Opens Phase 2 gate G1.

| # | Type | Task |
|---|---|---|
| [#41](https://github.com/harisama1/may-anh-stm32h7/issues/41) | study | P1 Ch.04 – GPIO, ngắt, timer và nút bấm |
| [#42](https://github.com/harisama1/may-anh-stm32h7/issues/42) | build | P1 L4.1 – Đo dội phím (lõi) |
| [#44](https://github.com/harisama1/may-anh-stm32h7/issues/44) | build | P1 L4.3 – Bảy cách chống dội (lõi: C; rộng: tất cả) |
| [#47](https://github.com/harisama1/may-anh-stm32h7/issues/47) | study | P1 Ch.05 – Cảm biến ảnh OV5640: nguyên lý, nguồn, XCLK, SCCB, cấu hình thanh ghi |
| [#48](https://github.com/harisama1/may-anh-stm32h7/issues/48) | build | P1 L5.1 – Nguồn và trình tự bật (lõi) |
| [#49](https://github.com/harisama1/may-anh-stm32h7/issues/49) | build | P1 L5.2 – Đọc chip ID bằng 5 cách SCCB (lõi: A, D; rộng: B, C, E) |
| [#51](https://github.com/harisama1/may-anh-stm32h7/issues/51) | build | P1 L5.4 – Ghi bảng khởi tạo và kiểm chứng (lõi) |
| [#52](https://github.com/harisama1/may-anh-stm32h7/issues/52) | build | P1 L5.5 – Test pattern (lõi) |
| [#55](https://github.com/harisama1/may-anh-stm32h7/issues/55) | study | P1 Ch.06 – DCMI và DMA: đưa dữ liệu ảnh từ cảm biến vào bộ nhớ |
| [#56](https://github.com/harisama1/may-anh-stm32h7/issues/56) | build | P1 L6.1 – Snapshot QVGA RGB565 + test pattern (lõi) |
| [#57](https://github.com/harisama1/may-anh-stm32h7/issues/57) | build | P1 L6.2 – Bắt overrun có chủ đích (lõi) |
| [#154](https://github.com/harisama1/may-anh-stm32h7/issues/154) | build | P1 Capstone M2 (gate G1): first OV5640 frame, pin map proven (capstone) |

### [P1-M3 Capture pipeline (Ch.06b–08)](https://github.com/harisama1/may-anh-stm32h7/milestone/4)

Continuous DCMI/DMA, JPEG mode, LCD over FMC, SD card + FatFs.

| # | Type | Task |
|---|---|---|
| [#59](https://github.com/harisama1/may-anh-stm32h7/issues/59) | build | P1 L6.4 – Continuous DBM (cách C) và theo dải (cách D) (lõi) |
| [#60](https://github.com/harisama1/may-anh-stm32h7/issues/60) | build | P1 L6.5 – JPEG mode (lõi, cách G) |
| [#65](https://github.com/harisama1/may-anh-stm32h7/issues/65) | study | P1 Ch.07 – Hiển thị: LCD 8080 qua FMC, SPI, chuyển màu, scale, đồ hoạ |
| [#66](https://github.com/harisama1/may-anh-stm32h7/issues/66) | build | P1 L7.1 – Bit-bang 8080 rồi FMC (lõi: FMC) |
| [#67](https://github.com/harisama1/may-anh-stm32h7/issues/67) | build | P1 L7.2 – Cache/MPU với FMC (lõi, cùng L2.4) |
| [#68](https://github.com/harisama1/may-anh-stm32h7/issues/68) | build | P1 L7.3 – DMA ra LCD + chống rách (lõi) |
| [#69](https://github.com/harisama1/may-anh-stm32h7/issues/69) | build | P1 L7.4 – Viewfinder hoàn chỉnh (lõi) |
| [#75](https://github.com/harisama1/may-anh-stm32h7/issues/75) | study | P1 Ch.08 – Thẻ SD: giao thức, SPI vs SDMMC, FatFs, độ trễ ghi |
| [#77](https://github.com/harisama1/may-anh-stm32h7/issues/77) | build | P1 L8.2 – SDMMC 4-bit + IDMA (lõi) |
| [#79](https://github.com/harisama1/may-anh-stm32h7/issues/79) | build | P1 L8.4 – FatFs: 5 cấu hình (lõi) |
| [#155](https://github.com/harisama1/may-anh-stm32h7/issues/155) | build | P1 Capstone M3: live preview + raw frame to SD (capstone) |

### [P1-M4 Gate G2: measurements (SD latency, power)](https://github.com/harisama1/may-anh-stm32h7/milestone/5)

SD write-latency histogram and current table per mode. Opens Phase 2 gate G2.

| # | Type | Task |
|---|---|---|
| [#78](https://github.com/harisama1/may-anh-stm32h7/issues/78) | build | P1 L8.3 – Đo trần tốc độ bằng ghi block thô (lõi) |
| [#130](https://github.com/harisama1/may-anh-stm32h7/issues/130) | study | P1 Ch.14 – Năng lượng: đo dòng, chế độ tiết kiệm, ước lượng pin (gate G2) |
| [#131](https://github.com/harisama1/may-anh-stm32h7/issues/131) | build | P1 L14.1 – Dựng hệ đo (lõi) |
| [#132](https://github.com/harisama1/may-anh-stm32h7/issues/132) | build | P1 L14.2 – Bảng dòng theo khối và chế độ (lõi, **gate G2**) |
| [#133](https://github.com/harisama1/may-anh-stm32h7/issues/133) | build | P1 L14.3 – Thử 9 cách tiết kiệm (lõi: C, E, F; rộng: tất cả) |
| [#134](https://github.com/harisama1/may-anh-stm32h7/issues/134) | build | P1 L14.4 – Ước lượng pin cho Phase 2 (lõi) |
| [#136](https://github.com/harisama1/may-anh-stm32h7/issues/136) | build | P1 L14.6 – ADC: đo điện áp pin và nhiệt độ chip (lõi) |
| [#156](https://github.com/harisama1/may-anh-stm32h7/issues/156) | build | P1 Capstone M4 (gate G2): current table + SD latency histogram (capstone) |

### [P1-M5 Gate G4: stable firmware base (Ch.09–12)](https://github.com/harisama1/may-anh-stm32h7/milestone/6)

Software architecture, still JPEG, MJPEG AVI, USB. Gate G4.

| # | Type | Task |
|---|---|---|
| [#80](https://github.com/harisama1/may-anh-stm32h7/issues/80) | build | P1 L8.5 – Task ghi + buffer chịu độ trễ (lõi; làm **sau** Ch.09 vì cần task/hàng đợi, nhưng số đo L8.3 thì làm ngay) |
| [#84](https://github.com/harisama1/may-anh-stm32h7/issues/84) | study | P1 Ch.09 – Kiến trúc phần mềm: từ superloop đến active object và RTOS |
| [#85](https://github.com/harisama1/may-anh-stm32h7/issues/85) | build | P1 L9.1 – Ứng dụng mẫu theo A, B, D, E (lõi: B, E) |
| [#88](https://github.com/harisama1/may-anh-stm32h7/issues/88) | build | P1 L9.4 – Buffer pool zero-copy (lõi) |
| [#93](https://github.com/harisama1/may-anh-stm32h7/issues/93) | study | P1 Ch.10 – Chụp ảnh tĩnh: chế độ preview/capture, JPEG, EXIF |
| [#94](https://github.com/harisama1/may-anh-stm32h7/issues/94) | build | P1 L10.1 – Chuỗi chụp cơ bản (lõi) |
| [#95](https://github.com/harisama1/may-anh-stm32h7/issues/95) | build | P1 L10.2 – Giải mã header JPEG bằng tay (lõi) |
| [#96](https://github.com/harisama1/may-anh-stm32h7/issues/96) | build | P1 L10.3 – Shutter lag (lõi) |
| [#102](https://github.com/harisama1/may-anh-stm32h7/issues/102) | study | P1 Ch.11 – Quay video: MJPEG, container AVI, buffer, điều khiển bitrate |
| [#103](https://github.com/harisama1/may-anh-stm32h7/issues/103) | build | P1 L11.1 – MJPEG thô rồi AVI (lõi) |
| [#104](https://github.com/harisama1/may-anh-stm32h7/issues/104) | build | P1 L11.2 – Mô phỏng buffer (lõi) |
| [#105](https://github.com/harisama1/may-anh-stm32h7/issues/105) | build | P1 L11.3 – Đo thật và so với mô phỏng (lõi) |
| [#110](https://github.com/harisama1/may-anh-stm32h7/issues/110) | study | P1 Ch.12 – USB: từ gói tin đến class (CDC, MSC, DFU, UVC, composite) |
| [#111](https://github.com/harisama1/may-anh-stm32h7/issues/111) | build | P1 L12.1 – CDC: enumeration dưới kính hiển vi (lõi) |
| [#113](https://github.com/harisama1/may-anh-stm32h7/issues/113) | build | P1 L12.3 – MSC với RAM disk rồi SD (lõi) |
| [#157](https://github.com/harisama1/may-anh-stm32h7/issues/157) | build | P1 Capstone M5 (gate G4): JPEG still + MJPEG AVI + USB MSC together (capstone) |

### [P1-M6 Gate G5: PCB-ready firmware (Ch.13, 15, 16, B4–B5)](https://github.com/harisama1/may-anh-stm32h7/milestone/7)

Bootloader, reliability and testing, capstone v0.1, Phase 1 report. Gate G5.

| # | Type | Task |
|---|---|---|
| [#119](https://github.com/harisama1/may-anh-stm32h7/issues/119) | study | P1 Ch.13 – Bootloader: từ boot ROM đến cập nhật an toàn và secure boot |
| [#120](https://github.com/harisama1/may-anh-stm32h7/issues/120) | build | P1 L13.1 – ROM bootloader (lõi) |
| [#121](https://github.com/harisama1/may-anh-stm32h7/issues/121) | build | P1 L13.2 – Bootloader tối thiểu + nhảy sang app (lõi) |
| [#122](https://github.com/harisama1/may-anh-stm32h7/issues/122) | build | P1 L13.3 – Giao thức UART/CDC tự thiết kế (lõi: phần thiết kế) |
| [#123](https://github.com/harisama1/may-anh-stm32h7/issues/123) | build | P1 L13.4 – Image header + A/B + rollback (lõi) |
| [#124](https://github.com/harisama1/may-anh-stm32h7/issues/124) | build | P1 L13.5 – USB DFU tự viết (lõi) |
| [#125](https://github.com/harisama1/may-anh-stm32h7/issues/125) | build | P1 L13.6 – Cập nhật từ SD (lõi) |
| [#137](https://github.com/harisama1/may-anh-stm32h7/issues/137) | study | P1 Ch.15 – Độ tin cậy và kiểm thử: watchdog, xử lý lỗi, test trên PC, HIL, CI |
| [#138](https://github.com/harisama1/may-anh-stm32h7/issues/138) | build | P1 L15.1 – Watchdog điểm danh (lõi) |
| [#141](https://github.com/harisama1/may-anh-stm32h7/issues/141) | build | P1 L15.4 – Unit test trên PC (lõi) |
| [#151](https://github.com/harisama1/may-anh-stm32h7/issues/151) | build | P1 B4 – App tự nhảy vào ROM bootloader (không bấm BOOT0) |
| [#152](https://github.com/harisama1/may-anh-stm32h7/issues/152) | build | P1 B5 – Bootloader riêng |
| [#158](https://github.com/harisama1/may-anh-stm32h7/issues/158) | build | P1 Capstone Phase 1: camera firmware v0.1 (Ch.16) (capstone) |
| [#159](https://github.com/harisama1/may-anh-stm32h7/issues/159) | build | P1 Phase 1 report |

### [P1-B Breadth path (all non-core labs)](https://github.com/harisama1/may-anh-stm32h7/milestone/8)

Every non-core lab from Phase 1 chapters. Do any time after the chapter's study ticket; not needed for gates.

| # | Type | Task |
|---|---|---|
| [#14](https://github.com/harisama1/may-anh-stm32h7/issues/14) | build | P1 L1.3 – HAL vs LL vs thanh ghi |
| [#15](https://github.com/harisama1/may-anh-stm32h7/issues/15) | build | P1 L1.4 – Gặp lỗi `volatile` có chủ đích |
| [#16](https://github.com/harisama1/may-anh-stm32h7/issues/16) | build | P1 L1.5 – Bare-metal từ con số 0 (cách C) |
| [#17](https://github.com/harisama1/may-anh-stm32h7/issues/17) | build | P1 L1.6 – CI |
| [#18](https://github.com/harisama1/may-anh-stm32h7/issues/18) | build | P1 L1.7 – [DỰ ÁN KHÁC] Blink + UART bằng Rust embassy |
| [#23](https://github.com/harisama1/may-anh-stm32h7/issues/23) | build | P1 L1b.4 – Đọc–sửa–ghi không atomic |
| [#24](https://github.com/harisama1/may-anh-stm32h7/issues/24) | build | P1 L1b.5 – Compiler và undefined behavior |
| [#25](https://github.com/harisama1/may-anh-stm32h7/issues/25) | build | P1 L1b.6 – [Nâng cao] `restrict` và aliasing |
| [#30](https://github.com/harisama1/may-anh-stm32h7/issues/30) | build | P1 L2.4 – MPU cho FMC |
| [#31](https://github.com/harisama1/may-anh-stm32h7/issues/31) | build | P1 L2.5 – Code ở ITCM |
| [#32](https://github.com/harisama1/may-anh-stm32h7/issues/32) | build | P1 L2.6 – [DỰ ÁN KHÁC] Chia shared TCM (chỉ có trên H72x/73x) |
| [#36](https://github.com/harisama1/may-anh-stm32h7/issues/36) | build | P1 L3.2 – Clock bằng thanh ghi, cố tình sai thứ tự |
| [#38](https://github.com/harisama1/may-anh-stm32h7/issues/38) | build | P1 L3.4 – So sánh 6 kênh log |
| [#39](https://github.com/harisama1/may-anh-stm32h7/issues/39) | build | P1 L3.5 – [Nâng cao] Log tokenized |
| [#43](https://github.com/harisama1/may-anh-stm32h7/issues/43) | build | P1 L4.2 – Đo độ trễ ngắt |
| [#45](https://github.com/harisama1/may-anh-stm32h7/issues/45) | build | P1 L4.4 – Máy trạng thái sự kiện |
| [#46](https://github.com/harisama1/may-anh-stm32h7/issues/46) | build | P1 L4.5 – Timer cơ bản |
| [#50](https://github.com/harisama1/may-anh-stm32h7/issues/50) | build | P1 L5.3 – Phục hồi bus I2C |
| [#53](https://github.com/harisama1/may-anh-stm32h7/issues/53) | build | P1 L5.6 – Khám phá ISP |
| [#54](https://github.com/harisama1/may-anh-stm32h7/issues/54) | build | P1 L5.7 – Nạp firmware AF (nếu module có AF) |
| [#58](https://github.com/harisama1/may-anh-stm32h7/issues/58) | build | P1 L6.3 – Cách A: polling |
| [#61](https://github.com/harisama1/may-anh-stm32h7/issues/61) | build | P1 L6.6 – Viewfinder zero-copy (cách F) – làm cùng Ch.07 |
| [#62](https://github.com/harisama1/may-anh-stm32h7/issues/62) | build | P1 L6.7 – MDMA linked-list (cách E) |
| [#63](https://github.com/harisama1/may-anh-stm32h7/issues/63) | build | P1 L6.8 – [DỰ ÁN KHÁC] GPIO + timer + DMA (cách I) |
| [#64](https://github.com/harisama1/may-anh-stm32h7/issues/64) | build | P1 L6.9 – [DỰ ÁN KHÁC] PSSI (bỏ qua trên H750) |
| [#70](https://github.com/harisama1/may-anh-stm32h7/issues/70) | build | P1 L7.5 – 6 cách chuyển màu |
| [#71](https://github.com/harisama1/may-anh-stm32h7/issues/71) | build | P1 L7.6 – 4 cách scale |
| [#72](https://github.com/harisama1/may-anh-stm32h7/issues/72) | build | P1 L7.7 – Overlay và font |
| [#73](https://github.com/harisama1/may-anh-stm32h7/issues/73) | build | P1 L7.8 – [DỰ ÁN KHÁC] SPI LCD |
| [#74](https://github.com/harisama1/may-anh-stm32h7/issues/74) | build | P1 L7.9 – [DỰ ÁN KHÁC] LVGL |
| [#76](https://github.com/harisama1/may-anh-stm32h7/issues/76) | build | P1 L8.1 – Driver SPI tự viết (rộng, nhưng **rất nên làm**) |
| [#81](https://github.com/harisama1/may-anh-stm32h7/issues/81) | build | P1 L8.6 – Mất điện giữa chừng |
| [#82](https://github.com/harisama1/may-anh-stm32h7/issues/82) | build | P1 L8.7 – Phát hiện cắm/rút thẻ |
| [#83](https://github.com/harisama1/may-anh-stm32h7/issues/83) | build | P1 L8.8 – [Nâng cao] Đọc thanh ghi SD Status |
| [#86](https://github.com/harisama1/may-anh-stm32h7/issues/86) | build | P1 L9.2 – FreeRTOS từ bên trong |
| [#87](https://github.com/harisama1/may-anh-stm32h7/issues/87) | build | P1 L9.3 – Priority inversion có chủ đích |
| [#89](https://github.com/harisama1/may-anh-stm32h7/issues/89) | build | P1 L9.5 – Ring buffer SPSC lock-free |
| [#90](https://github.com/harisama1/may-anh-stm32h7/issues/90) | build | P1 L9.6 – Statechart máy ảnh |
| [#91](https://github.com/harisama1/may-anh-stm32h7/issues/91) | build | P1 L9.7 – [DỰ ÁN KHÁC] Time-triggered scheduler |
| [#92](https://github.com/harisama1/may-anh-stm32h7/issues/92) | build | P1 L9.8 – [DỰ ÁN KHÁC] ThreadX |
| [#97](https://github.com/harisama1/may-anh-stm32h7/issues/97) | build | P1 L10.4 – Thêm EXIF |
| [#98](https://github.com/harisama1/may-anh-stm32h7/issues/98) | build | P1 L10.5 – Stream thẳng ra SD (cách B) |
| [#99](https://github.com/harisama1/may-anh-stm32h7/issues/99) | build | P1 L10.6 – Tự viết bộ nén JPEG baseline (cách C, rộng nhưng rất giá trị) |
| [#100](https://github.com/harisama1/may-anh-stm32h7/issues/100) | build | P1 L10.7 – JPEG codec phần cứng (cách D) |
| [#101](https://github.com/harisama1/may-anh-stm32h7/issues/101) | build | P1 L10.8 – RAW (cách E) |
| [#106](https://github.com/harisama1/may-anh-stm32h7/issues/106) | build | P1 L11.4 – Rate control |
| [#107](https://github.com/harisama1/may-anh-stm32h7/issues/107) | build | P1 L11.5 – Mất điện khi quay |
| [#108](https://github.com/harisama1/may-anh-stm32h7/issues/108) | build | P1 L11.6 – [Nâng cao] OpenDML hoặc chia file |
| [#109](https://github.com/harisama1/may-anh-stm32h7/issues/109) | build | P1 L11.7 – [DỰ ÁN KHÁC] Đọc cấu trúc MP4 |
| [#112](https://github.com/harisama1/may-anh-stm32h7/issues/112) | build | P1 L12.2 – Throughput CDC/bulk |
| [#114](https://github.com/harisama1/may-anh-stm32h7/issues/114) | build | P1 L12.4 – Gây hỏng có chủ đích |
| [#115](https://github.com/harisama1/may-anh-stm32h7/issues/115) | build | P1 L12.5 – Chuyển sang TinyUSB, composite CDC + MSC |
| [#116](https://github.com/harisama1/may-anh-stm32h7/issues/116) | build | P1 L12.6 – Shell lệnh qua CDC |
| [#117](https://github.com/harisama1/may-anh-stm32h7/issues/117) | build | P1 L12.7 – UVC webcam (rộng) |
| [#118](https://github.com/harisama1/may-anh-stm32h7/issues/118) | build | P1 L12.8 – [Nâng cao] Viết lại EP0 từ thanh ghi (cách D) |
| [#126](https://github.com/harisama1/may-anh-stm32h7/issues/126) | build | P1 L13.7 – [DỰ ÁN KHÁC] UF2 |
| [#127](https://github.com/harisama1/may-anh-stm32h7/issues/127) | build | P1 L13.8 – [Bảo mật 1] Chữ ký số |
| [#128](https://github.com/harisama1/may-anh-stm32h7/issues/128) | build | P1 L13.9 – [Bảo mật 2] Anti-rollback + khoá |
| [#129](https://github.com/harisama1/may-anh-stm32h7/issues/129) | build | P1 L13.10 – [Bảo mật 3] Đọc kiến trúc tham chiếu |
| [#135](https://github.com/harisama1/may-anh-stm32h7/issues/135) | build | P1 L14.5 – [Nâng cao] Đo đỉnh dòng |
| [#139](https://github.com/harisama1/may-anh-stm32h7/issues/139) | build | P1 L15.2 – Crash log |
| [#140](https://github.com/harisama1/may-anh-stm32h7/issues/140) | build | P1 L15.3 – Hồi phục cục bộ |
| [#142](https://github.com/harisama1/may-anh-stm32h7/issues/142) | build | P1 L15.5 – Fuzzing parser |
| [#143](https://github.com/harisama1/may-anh-stm32h7/issues/143) | build | P1 L15.6 – HIL tự động |
| [#144](https://github.com/harisama1/may-anh-stm32h7/issues/144) | build | P1 L15.7 – Phân tích tĩnh + CI |
| [#145](https://github.com/harisama1/may-anh-stm32h7/issues/145) | build | P1 L15.8 – [Nâng cao] MISRA C |

## Phase 2

### [P2-M1 Architecture & tools (Ch.00–01)](https://github.com/harisama1/may-anh-stm32h7/milestone/9)

KiCad workflow, block diagram, budgets, LQFP pin map. Needs Phase 1 G1/G2 data.

| # | Type | Task |
|---|---|---|
| [#160](https://github.com/harisama1/may-anh-stm32h7/issues/160) | build | P2 Decide the PCB MCU (H723ZG vs H750ZB) and update docs/phase2 |
| [#161](https://github.com/harisama1/may-anh-stm32h7/issues/161) | study | P2 Ch.00 – Quy trình thiết kế PCB, công cụ và tổ chức project |
| [#162](https://github.com/harisama1/may-anh-stm32h7/issues/162) | build | P2 L0.1 – Dựng project (lõi) |
| [#163](https://github.com/harisama1/may-anh-stm32h7/issues/163) | build | P2 L0.2 – Kiểm một footprint từ đầu (lõi) |
| [#165](https://github.com/harisama1/may-anh-stm32h7/issues/165) | study | P2 Ch.01 – Kiến trúc phần cứng: sơ đồ khối, cây nguồn, ngân sách, chốt pin map |
| [#166](https://github.com/harisama1/may-anh-stm32h7/issues/166) | build | P2 L1.1 – Sơ đồ khối + cây nguồn (lõi) |
| [#167](https://github.com/harisama1/may-anh-stm32h7/issues/167) | build | P2 L1.2 – Ngân sách dòng (lõi, cần G2) |
| [#168](https://github.com/harisama1/may-anh-stm32h7/issues/168) | build | P2 L1.3 – Pin map LQFP144 (lõi, G1) |

### [P2-M2 Schematic blocks (Ch.02–06)](https://github.com/harisama1/may-anh-stm32h7/milestone/10)

Power, MCU core, external memory, camera/LCD, SD/USB/buttons.

| # | Type | Task |
|---|---|---|
| [#171](https://github.com/harisama1/may-anh-stm32h7/issues/171) | study | P2 Ch.02 – Nguồn điện: USB-C, bảo vệ, sạc pin, power-path, buck-boost, LDO, bật/tắt mềm, đo pin |
| [#172](https://github.com/harisama1/may-anh-stm32h7/issues/172) | build | P2 L2.1 – Chọn IC và kiểm hàng (lõi) |
| [#173](https://github.com/harisama1/may-anh-stm32h7/issues/173) | build | P2 L2.2 – Tính toán (lõi) |
| [#174](https://github.com/harisama1/may-anh-stm32h7/issues/174) | build | P2 L2.3 – Mô phỏng (lõi) |
| [#175](https://github.com/harisama1/may-anh-stm32h7/issues/175) | build | P2 L2.4 – Vẽ schematic sheet `power` (lõi) |
| [#178](https://github.com/harisama1/may-anh-stm32h7/issues/178) | study | P2 Ch.03 – Khối MCU: nguồn, decoupling, thạch anh, reset, boot, debug |
| [#179](https://github.com/harisama1/may-anh-stm32h7/issues/179) | build | P2 L3.1 – Vẽ sheet `mcu` (lõi) |
| [#180](https://github.com/harisama1/may-anh-stm32h7/issues/180) | build | P2 L3.2 – Tính thạch anh (lõi) |
| [#183](https://github.com/harisama1/may-anh-stm32h7/issues/183) | study | P2 Ch.04 – Bộ nhớ ngoài: SDRAM, HyperRAM/PSRAM, flash |
| [#184](https://github.com/harisama1/may-anh-stm32h7/issues/184) | build | P2 L4.1 – Đọc datasheet SDRAM (lõi) |
| [#185](https://github.com/harisama1/may-anh-stm32h7/issues/185) | build | P2 L4.2 – Vẽ sheet `memory` (lõi) |
| [#186](https://github.com/harisama1/may-anh-stm32h7/issues/186) | build | P2 L4.3 – Bảng ràng buộc layout (lõi, giao cho Ch.10) |
| [#189](https://github.com/harisama1/may-anh-stm32h7/issues/189) | study | P2 Ch.05 – Camera và LCD trên PCB: đầu nối, mức logic, nguồn sạch, đèn nền |
| [#190](https://github.com/harisama1/may-anh-stm32h7/issues/190) | build | P2 L5.1 – Đối chiếu pinout module (lõi) |
| [#191](https://github.com/harisama1/may-anh-stm32h7/issues/191) | build | P2 L5.2 – Tính biên mức logic (lõi) |
| [#192](https://github.com/harisama1/may-anh-stm32h7/issues/192) | build | P2 L5.3 – Vẽ sheet `camera` (lõi) |
| [#193](https://github.com/harisama1/may-anh-stm32h7/issues/193) | build | P2 L5.4 – Vẽ sheet `lcd` (lõi) |
| [#195](https://github.com/harisama1/may-anh-stm32h7/issues/195) | study | P2 Ch.06 – Thẻ SD, USB-C dữ liệu, nút bấm, LED, pin RTC |
| [#196](https://github.com/harisama1/may-anh-stm32h7/issues/196) | build | P2 L6.1 – Sheet `storage_usb` (lõi) |
| [#197](https://github.com/harisama1/may-anh-stm32h7/issues/197) | build | P2 L6.2 – Sheet `ui` (lõi) |
| [#198](https://github.com/harisama1/may-anh-stm32h7/issues/198) | build | P2 L6.3 – Chọn và kiểm footprint (lõi) |

### [P2-M3 Gate G3: schematic verified (Ch.07)](https://github.com/harisama1/may-anh-stm32h7/milestone/11)

Calc sheets, ERC, net compare, SPICE, review checklist, BOM from VN stock.

| # | Type | Task |
|---|---|---|
| [#200](https://github.com/harisama1/may-anh-stm32h7/issues/200) | study | P2 Ch.07 – Kiểm chứng schematic trước khi layout (gate G3) |
| [#201](https://github.com/harisama1/may-anh-stm32h7/issues/201) | build | P2 L7.1 – ERC sạch (lõi) |
| [#202](https://github.com/harisama1/may-anh-stm32h7/issues/202) | build | P2 L7.2 – So sánh net với pin map (lõi) |
| [#203](https://github.com/harisama1/may-anh-stm32h7/issues/203) | build | P2 L7.3 – Bảng tính tổng (lõi) |
| [#204](https://github.com/harisama1/may-anh-stm32h7/issues/204) | build | P2 L7.4 – Mô phỏng (lõi: 3 mạch) |
| [#205](https://github.com/harisama1/may-anh-stm32h7/issues/205) | build | P2 L7.5 – Checklist review (lõi) |
| [#206](https://github.com/harisama1/may-anh-stm32h7/issues/206) | build | P2 L7.6 – BOM và hàng VN (lõi) |
| [#207](https://github.com/harisama1/may-anh-stm32h7/issues/207) | build | P2 L7.7 – In 1:1 (lõi) |

### [P2-M4 Gate G4: stackup, placement, routing (Ch.08–10)](https://github.com/harisama1/may-anh-stm32h7/milestone/12)

Stackup/impedance, block-first placement, routing, stitch last, DRC 0/0/0.

| # | Type | Task |
|---|---|---|
| [#209](https://github.com/harisama1/may-anh-stm32h7/issues/209) | study | P2 Ch.08 – Stackup, trở kháng, khung board, floorplan khối |
| [#210](https://github.com/harisama1/may-anh-stm32h7/issues/210) | build | P2 L8.1 – Chọn stackup (lõi) |
| [#211](https://github.com/harisama1/may-anh-stm32h7/issues/211) | build | P2 L8.2 – Khung board (lõi) |
| [#212](https://github.com/harisama1/may-anh-stm32h7/issues/212) | build | P2 L8.3 – 3 phương án floorplan (lõi) |
| [#215](https://github.com/harisama1/may-anh-stm32h7/issues/215) | study | P2 Ch.09 – Đặt linh kiện |
| [#216](https://github.com/harisama1/may-anh-stm32h7/issues/216) | build | P2 L9.1 – Đặt từng khối (lõi) |
| [#217](https://github.com/harisama1/may-anh-stm32h7/issues/217) | build | P2 L9.2 – Bảng kiểm đặt linh kiện (lõi) |
| [#218](https://github.com/harisama1/may-anh-stm32h7/issues/218) | build | P2 L9.3 – Thử route sơ bộ (lõi) |
| [#220](https://github.com/harisama1/may-anh-stm32h7/issues/220) | study | P2 Ch.10 – Đi dây: thứ tự, tín hiệu nhanh, nguồn, làm sạch, stitching via, DRC (gate G4) |
| [#221](https://github.com/harisama1/may-anh-stm32h7/issues/221) | build | P2 L10.1 – Nhóm SDRAM (lõi) |
| [#222](https://github.com/harisama1/may-anh-stm32h7/issues/222) | build | P2 L10.2 – DCMI, SDMMC, USB, thạch anh (lõi) |
| [#223](https://github.com/harisama1/may-anh-stm32h7/issues/223) | build | P2 L10.3 – Nguồn (lõi) |
| [#224](https://github.com/harisama1/may-anh-stm32h7/issues/224) | build | P2 L10.4 – Phần còn lại + làm sạch (lõi) |
| [#225](https://github.com/harisama1/may-anh-stm32h7/issues/225) | build | P2 L10.5 – Stitching via cuối cùng (lõi) |
| [#226](https://github.com/harisama1/may-anh-stm32h7/issues/226) | build | P2 L10.6 – DRC 0/0/0 + review (lõi, G4) |

### [P2-M5 Manufacturing & assembly (Ch.11)](https://github.com/harisama1/may-anh-stm32h7/milestone/13)

Fabrication outputs, DFM, assembly and soldering LQFP/TSOP.

| # | Type | Task |
|---|---|---|
| [#228](https://github.com/harisama1/may-anh-stm32h7/issues/228) | study | P2 Ch.11 – Sản xuất và lắp ráp: file, DFM, đặt mạch, 5 cách hàn |
| [#229](https://github.com/harisama1/may-anh-stm32h7/issues/229) | build | P2 L11.1 – Xuất và kiểm file (lõi) |
| [#230](https://github.com/harisama1/may-anh-stm32h7/issues/230) | build | P2 L11.2 – Đặt hàng (lõi) |
| [#231](https://github.com/harisama1/may-anh-stm32h7/issues/231) | build | P2 L11.3 – Luyện hàn (lõi) |
| [#232](https://github.com/harisama1/may-anh-stm32h7/issues/232) | build | P2 L11.4 – Lắp ráp theo khối (lõi) |

### [P2-M6 Gate G5: bring-up (Ch.12)](https://github.com/harisama1/may-anh-stm32h7/milestone/14)

First power-up step by step, SDRAM test, Phase 1 firmware on own board.

| # | Type | Task |
|---|---|---|
| [#234](https://github.com/harisama1/may-anh-stm32h7/issues/234) | study | P2 Ch.12 – Bring-up: cấp điện lần đầu và cho từng khối chạy (gate G5) |
| [#235](https://github.com/harisama1/may-anh-stm32h7/issues/235) | build | P2 L12.1 – Test SDRAM nghiêm ngặt (lõi) |
| [#236](https://github.com/harisama1/may-anh-stm32h7/issues/236) | build | P2 L12.2 – Firmware Phase 1 → PCB (lõi) |

### [P2-M7 Measurement, rev B, capstone (Ch.13–14)](https://github.com/harisama1/may-anh-stm32h7/milestone/15)

Power/thermal/current measurements vs Phase 1, issue list, rev B, Phase 2 report.

| # | Type | Task |
|---|---|---|
| [#238](https://github.com/harisama1/may-anh-stm32h7/issues/238) | study | P2 Ch.13 – Đo kiểm board thật và chuẩn bị rev B |
| [#239](https://github.com/harisama1/may-anh-stm32h7/issues/239) | build | P2 L13.1 – Bảng tính vs đo (lõi) |
| [#240](https://github.com/harisama1/may-anh-stm32h7/issues/240) | build | P2 L13.2 – NF1: thời gian quay bằng pin (lõi) |
| [#241](https://github.com/harisama1/may-anh-stm32h7/issues/241) | build | P2 L13.3 – So sánh board dev vs PCB (lõi) |
| [#242](https://github.com/harisama1/may-anh-stm32h7/issues/242) | build | P2 L13.4 – Errata rev A → danh sách rev B (lõi) |
| [#244](https://github.com/harisama1/may-anh-stm32h7/issues/244) | build | P2 Capstone Phase 2: board rev A (Ch.14) (capstone) |
| [#245](https://github.com/harisama1/may-anh-stm32h7/issues/245) | build | P2 Phase 2 report |

### [P2-B Breadth path (all non-core labs)](https://github.com/harisama1/may-anh-stm32h7/milestone/16)

Every non-core lab from Phase 2 chapters.

| # | Type | Task |
|---|---|---|
| [#164](https://github.com/harisama1/may-anh-stm32h7/issues/164) | build | P2 L0.3 – Thử cách C cho một khối (rộng) |
| [#169](https://github.com/harisama1/may-anh-stm32h7/issues/169) | build | P2 L1.4 – Ngân sách băng thông |
| [#170](https://github.com/harisama1/may-anh-stm32h7/issues/170) | build | P2 L1.5 – Kích thước board sơ bộ |
| [#176](https://github.com/harisama1/may-anh-stm32h7/issues/176) | build | P2 L2.5 – [Rộng] Thử trên breadboard trước |
| [#177](https://github.com/harisama1/may-anh-stm32h7/issues/177) | build | P2 L2.6 – [Rộng] Đọc CC để biết công suất nguồn |
| [#181](https://github.com/harisama1/may-anh-stm32h7/issues/181) | build | P2 L3.3 – Bảng so sánh debug + chọn |
| [#182](https://github.com/harisama1/may-anh-stm32h7/issues/182) | build | P2 L3.4 – [Rộng] Đọc errata về nguồn/clock |
| [#187](https://github.com/harisama1/may-anh-stm32h7/issues/187) | build | P2 L4.4 – Kế hoạch test bộ nhớ (cho Ch.12) |
| [#188](https://github.com/harisama1/may-anh-stm32h7/issues/188) | build | P2 L4.5 – [Rộng] Phương án HyperRAM |
| [#194](https://github.com/harisama1/may-anh-stm32h7/issues/194) | build | P2 L5.5 – [Rộng] Mô phỏng ringing PCLK |
| [#199](https://github.com/harisama1/may-anh-stm32h7/issues/199) | build | P2 L6.4 – [Rộng] So sánh 3 IC ESD |
| [#208](https://github.com/harisama1/may-anh-stm32h7/issues/208) | build | P2 L7.8 – Review chéo (gate G3) |
| [#213](https://github.com/harisama1/may-anh-stm32h7/issues/213) | build | P2 L8.4 – [Rộng] Thử kblock |
| [#214](https://github.com/harisama1/may-anh-stm32h7/issues/214) | build | P2 L8.5 – [Rộng] Đo trở kháng thật |
| [#219](https://github.com/harisama1/may-anh-stm32h7/issues/219) | build | P2 L9.4 – [Rộng] So với kplace |
| [#227](https://github.com/harisama1/may-anh-stm32h7/issues/227) | build | P2 L10.7 – [Rộng] So sánh 3 cách |
| [#233](https://github.com/harisama1/may-anh-stm32h7/issues/233) | build | P2 L11.5 – [Rộng] Hồ sơ nhiệt hot plate |
| [#237](https://github.com/harisama1/may-anh-stm32h7/issues/237) | build | P2 L12.3 – [Rộng] Tìm lỗi có chủ đích |
| [#243](https://github.com/harisama1/may-anh-stm32h7/issues/243) | build | P2 L13.5 – [Rộng] Tiền kiểm EMC |

## Phase 3

### [P3-M1 Imaging foundations & ISP (Ch.00–01)](https://github.com/harisama1/may-anh-stm32h7/milestone/17)

PC-reference-first workflow, test images, quality metrics, own ISP from RAW.

| # | Type | Task |
|---|---|---|
| [#246](https://github.com/harisama1/may-anh-stm32h7/issues/246) | study | P3 Ch.00 – Nền tảng xử lý ảnh số và cách làm việc |
| [#247](https://github.com/harisama1/may-anh-stm32h7/issues/247) | build | P3 L0.1 – Môi trường (lõi) |
| [#248](https://github.com/harisama1/may-anh-stm32h7/issues/248) | build | P3 L0.2 – Đọc ảnh RAW của máy ảnh (lõi) |
| [#249](https://github.com/harisama1/may-anh-stm32h7/issues/249) | build | P3 L0.3 – Bộ ảnh thử (lõi) |
| [#250](https://github.com/harisama1/may-anh-stm32h7/issues/250) | build | P3 L0.4 – Thư viện thước đo (lõi) |
| [#251](https://github.com/harisama1/may-anh-stm32h7/issues/251) | study | P3 Ch.01 – Tự làm ISP từ ảnh RAW |
| [#252](https://github.com/harisama1/may-anh-stm32h7/issues/252) | build | P3 L1.1 – ISP tối thiểu (lõi) |
| [#253](https://github.com/harisama1/may-anh-stm32h7/issues/253) | build | P3 L1.2 – Năm cách demosaic (lõi: B, C, E; rộng: A, D) |
| [#254](https://github.com/harisama1/may-anh-stm32h7/issues/254) | build | P3 L1.3 – Hiệu chuẩn CCM (lõi) |

### [P3-M2 3A: AE, AWB, AF (Ch.02–04)](https://github.com/harisama1/may-anh-stm32h7/milestone/18)

Metering, exposure loop, flicker, AWB algorithms, focus metrics and search, VCM.

| # | Type | Task |
|---|---|---|
| [#257](https://github.com/harisama1/may-anh-stm32h7/issues/257) | study | P3 Ch.02 – Tự động phơi sáng (AE) |
| [#258](https://github.com/harisama1/may-anh-stm32h7/issues/258) | build | P3 L2.1 – Điều khiển tay (lõi) |
| [#259](https://github.com/harisama1/may-anh-stm32h7/issues/259) | build | P3 L2.2 – Sáu cách đo sáng (lõi: A, B, D; rộng: C, E, F) |
| [#260](https://github.com/harisama1/may-anh-stm32h7/issues/260) | build | P3 L2.3 – Bộ điều khiển và hội tụ (lõi) |
| [#261](https://github.com/harisama1/may-anh-stm32h7/issues/261) | build | P3 L2.4 – Chống nhấp nháy (lõi) |
| [#262](https://github.com/harisama1/may-anh-stm32h7/issues/262) | study | P3 Ch.03 – Cân bằng trắng tự động (AWB) |
| [#263](https://github.com/harisama1/may-anh-stm32h7/issues/263) | build | P3 L3.1 – Dữ liệu có đáp án (lõi) |
| [#264](https://github.com/harisama1/may-anh-stm32h7/issues/264) | build | P3 L3.2 – Sáu thuật toán (lõi: A, C, E; rộng: B, D, F) |
| [#265](https://github.com/harisama1/may-anh-stm32h7/issues/265) | build | P3 L3.3 – Hiệu chuẩn đường Planck (lõi cho E) |
| [#267](https://github.com/harisama1/may-anh-stm32h7/issues/267) | study | P3 Ch.04 – Lấy nét tự động (AF) bằng đo tương phản |
| [#268](https://github.com/harisama1/may-anh-stm32h7/issues/268) | build | P3 L4.1 – Điều khiển VCM và đặc tính (lõi) |
| [#269](https://github.com/harisama1/may-anh-stm32h7/issues/269) | build | P3 L4.2 – Sáu thước đo (lõi: A, B, C; rộng: D, E, F) |
| [#270](https://github.com/harisama1/may-anh-stm32h7/issues/270) | build | P3 L4.3 – Năm chiến lược (lõi: B, C + E; rộng: A, D) |
| [#271](https://github.com/harisama1/may-anh-stm32h7/issues/271) | build | P3 L4.4 – AF vùng và ưu tiên mặt |

### [P3-M3 Filters & M7 optimization (Ch.05–06)](https://github.com/harisama1/may-anh-stm32h7/milestone/19)

Point ops, CLAHE, convolution, denoise, HDR; tiling, fixed-point, SIMD, CMSIS-DSP, DMA2D, JPEG codec.

| # | Type | Task |
|---|---|---|
| [#273](https://github.com/harisama1/may-anh-stm32h7/issues/273) | study | P3 Ch.05 – Bộ lọc, nâng cao chất lượng và hiệu ứng |
| [#274](https://github.com/harisama1/may-anh-stm32h7/issues/274) | build | P3 L5.1 – Phép toán điểm bằng LUT (lõi) |
| [#275](https://github.com/harisama1/may-anh-stm32h7/issues/275) | build | P3 L5.2 – Histogram và CLAHE (lõi) |
| [#276](https://github.com/harisama1/may-anh-stm32h7/issues/276) | build | P3 L5.3 – Tích chập (lõi) |
| [#277](https://github.com/harisama1/may-anh-stm32h7/issues/277) | build | P3 L5.4 – Khử nhiễu (lõi: A, B, D; rộng: C, F) |
| [#278](https://github.com/harisama1/may-anh-stm32h7/issues/278) | build | P3 L5.5 – HDR (lõi: A; rộng: B, C) |
| [#280](https://github.com/harisama1/may-anh-stm32h7/issues/280) | study | P3 Ch.06 – Tối ưu xử lý ảnh trên Cortex-M7 |
| [#281](https://github.com/harisama1/may-anh-stm32h7/issues/281) | build | P3 L6.1 – Hồ sơ hiệu năng (lõi) |
| [#282](https://github.com/harisama1/may-anh-stm32h7/issues/282) | build | P3 L6.2 – Bậc thang tối ưu cho chuyển màu YUV→RGB (lõi) |
| [#283](https://github.com/harisama1/may-anh-stm32h7/issues/283) | build | P3 L6.3 – Bậc thang cho Gauss 5×5 và CLAHE (lõi) |
| [#284](https://github.com/harisama1/may-anh-stm32h7/issues/284) | build | P3 L6.4 – Kiểm tra đúng sau tối ưu (lõi) |

### [P3-M4 Embedded ML: scene & face (Ch.07–09)](https://github.com/harisama1/may-anh-stm32h7/milestone/20)

Data, training, quantization, deployment; scene classification; face detection for AE/AF.

| # | Type | Task |
|---|---|---|
| [#286](https://github.com/harisama1/may-anh-stm32h7/issues/286) | study | P3 Ch.07 – Học máy cho thiết bị nhúng: từ dữ liệu đến mô hình chạy trên H7 |
| [#287](https://github.com/harisama1/may-anh-stm32h7/issues/287) | build | P3 L7.1 – Quy trình dữ liệu (lõi) |
| [#288](https://github.com/harisama1/may-anh-stm32h7/issues/288) | build | P3 L7.2 – Mô hình mẫu từ đầu đến cuối (lõi) |
| [#289](https://github.com/harisama1/may-anh-stm32h7/issues/289) | build | P3 L7.3 – So sánh 4 cách (lõi: A, B; rộng: C, D) |
| [#290](https://github.com/harisama1/may-anh-stm32h7/issues/290) | build | P3 L7.4 – Đặt arena ở đâu (lõi) |
| [#292](https://github.com/harisama1/may-anh-stm32h7/issues/292) | study | P3 Ch.08 – Nhận diện cảnh để tự chọn chế độ chụp |
| [#293](https://github.com/harisama1/may-anh-stm32h7/issues/293) | build | P3 L8.1 – Dữ liệu (lõi) |
| [#294](https://github.com/harisama1/may-anh-stm32h7/issues/294) | build | P3 L8.2 – Luật tay và mô hình cổ điển (lõi: A, B) |
| [#295](https://github.com/harisama1/may-anh-stm32h7/issues/295) | build | P3 L8.3 – CNN (lõi: C; rộng: D, E) |
| [#296](https://github.com/harisama1/may-anh-stm32h7/issues/296) | build | P3 L8.4 – Gắn vào máy ảnh (lõi) |
| [#297](https://github.com/harisama1/may-anh-stm32h7/issues/297) | study | P3 Ch.09 – Phát hiện khuôn mặt và ưu tiên mặt cho AE/AF |
| [#298](https://github.com/harisama1/may-anh-stm32h7/issues/298) | build | P3 L9.1 – Ảnh tích phân + Viola–Jones (lõi) |
| [#299](https://github.com/harisama1/may-anh-stm32h7/issues/299) | build | P3 L9.2 – HOG + SVM (rộng) |
| [#300](https://github.com/harisama1/may-anh-stm32h7/issues/300) | build | P3 L9.3 – CNN detector (lõi) |
| [#301](https://github.com/harisama1/may-anh-stm32h7/issues/301) | build | P3 L9.4 – So sánh (lõi) |

### [P3-M5 Capstone v0.3 & report (Ch.10)](https://github.com/harisama1/may-anh-stm32h7/milestone/21)

Smart Auto mode + filters with the algorithm verification chain; Phase 3 report.

| # | Type | Task |
|---|---|---|
| [#303](https://github.com/harisama1/may-anh-stm32h7/issues/303) | build | P3 Capstone Phase 3: firmware v0.3 smart Auto (Ch.10) (capstone) |
| [#304](https://github.com/harisama1/may-anh-stm32h7/issues/304) | build | P3 Phase 3 report |

### [P3-B Breadth path (all non-core labs)](https://github.com/harisama1/may-anh-stm32h7/milestone/22)

Every non-core lab from Phase 3 chapters.

| # | Type | Task |
|---|---|---|
| [#255](https://github.com/harisama1/may-anh-stm32h7/issues/255) | build | P3 L1.4 – Lens shading |
| [#256](https://github.com/harisama1/may-anh-stm32h7/issues/256) | build | P3 L1.5 – Đưa lên MCU (rộng) |
| [#266](https://github.com/harisama1/may-anh-stm32h7/issues/266) | build | P3 L3.4 – Lên MCU + làm mượt cho video |
| [#272](https://github.com/harisama1/may-anh-stm32h7/issues/272) | build | P3 L4.5 – AF liên tục cho video (rộng) |
| [#279](https://github.com/harisama1/may-anh-stm32h7/issues/279) | build | P3 L5.6 – [Rộng] Focus stacking |
| [#285](https://github.com/harisama1/may-anh-stm32h7/issues/285) | build | P3 L6.5 – [Rộng] Mô hình roofline |
| [#291](https://github.com/harisama1/may-anh-stm32h7/issues/291) | build | P3 L7.5 – [Rộng] QAT |
| [#302](https://github.com/harisama1/may-anh-stm32h7/issues/302) | build | P3 L9.5 – Ưu tiên mặt (lõi) |

## Phase 4

### [P4-M1 Why N6 & platform (Ch.00–01)](https://github.com/harisama1/may-anh-stm32h7/milestone/23)

H7 vs N6 by Phase 1–3 measurements, dev kit, Cortex-M55/Helium, memory map, boot.

| # | Type | Task |
|---|---|---|
| [#305](https://github.com/harisama1/may-anh-stm32h7/issues/305) | study | P4 Ch.00 – Vì sao STM32N6, và có thật sự cần không |
| [#306](https://github.com/harisama1/may-anh-stm32h7/issues/306) | build | P4 L0.1 – Bảng giới hạn H7 (lõi) |
| [#307](https://github.com/harisama1/may-anh-stm32h7/issues/307) | build | P4 L0.2 – Chọn và mua dev kit (lõi) |
| [#308](https://github.com/harisama1/may-anh-stm32h7/issues/308) | build | P4 L0.3 – Tải tài liệu (lõi) |
| [#310](https://github.com/harisama1/may-anh-stm32h7/issues/310) | study | P4 Ch.01 – Cortex-M55, Helium, bộ nhớ và boot trên STM32N6 |
| [#311](https://github.com/harisama1/may-anh-stm32h7/issues/311) | build | P4 L1.1 – Ví dụ ST + đọc chuỗi boot (lõi) |
| [#312](https://github.com/harisama1/may-anh-stm32h7/issues/312) | build | P4 L1.2 – Project của bạn (lõi) |
| [#313](https://github.com/harisama1/may-anh-stm32h7/issues/313) | build | P4 L1.3 – Bảng bộ nhớ và master (lõi) |
| [#314](https://github.com/harisama1/may-anh-stm32h7/issues/314) | build | P4 L1.4 – Helium vs M7 (lõi) |

### [P4-M2 Port firmware to N6 (Ch.02)](https://github.com/harisama1/may-anh-stm32h7/milestone/24)

Hardware abstraction layer; what is kept, what is rewritten.

| # | Type | Task |
|---|---|---|
| [#315](https://github.com/harisama1/may-anh-stm32h7/issues/315) | study | P4 Ch.02 – Chuyển firmware máy ảnh sang STM32N6 |
| [#316](https://github.com/harisama1/may-anh-stm32h7/issues/316) | build | P4 L2.1 – Kiểm kê (lõi) |
| [#317](https://github.com/harisama1/may-anh-stm32h7/issues/317) | build | P4 L2.2 – Tách lớp trừu tượng trên H7 trước (lõi) |
| [#318](https://github.com/harisama1/may-anh-stm32h7/issues/318) | build | P4 L2.3 – Port N6 (lõi) |

### [P4-M3 MIPI CSI-2, ISP, H.264/MP4 (Ch.03–04)](https://github.com/harisama1/may-anh-stm32h7/milestone/25)

CSI-2, new sensor, hardware ISP and 3A vs Phase 3; hardware H.264, power-loss-safe MP4.

| # | Type | Task |
|---|---|---|
| [#320](https://github.com/harisama1/may-anh-stm32h7/issues/320) | study | P4 Ch.03 – MIPI CSI-2 và ISP phần cứng |
| [#321](https://github.com/harisama1/may-anh-stm32h7/issues/321) | build | P4 L3.1 – Ảnh đầu tiên (lõi) |
| [#322](https://github.com/harisama1/may-anh-stm32h7/issues/322) | build | P4 L3.2 – Đọc gói CSI-2 (lõi) |
| [#323](https://github.com/harisama1/may-anh-stm32h7/issues/323) | build | P4 L3.3 – ISP từng khối (lõi) |
| [#324](https://github.com/harisama1/may-anh-stm32h7/issues/324) | build | P4 L3.4 – 3A: A vs B vs C (lõi) |
| [#326](https://github.com/harisama1/may-anh-stm32h7/issues/326) | study | P4 Ch.04 – Video H.264 phần cứng và file MP4 |
| [#327](https://github.com/harisama1/may-anh-stm32h7/issues/327) | build | P4 L4.1 – Luồng thô (lõi) |
| [#328](https://github.com/harisama1/may-anh-stm32h7/issues/328) | build | P4 L4.2 – MP4 writer tự viết (lõi) |
| [#329](https://github.com/harisama1/may-anh-stm32h7/issues/329) | build | P4 L4.3 – Mất điện (lõi) |
| [#330](https://github.com/harisama1/may-anh-stm32h7/issues/330) | build | P4 L4.4 – Ma trận thông số + so với MJPEG (lõi) |

### [P4-M4 NPU & TrustZone secure boot (Ch.05–06)](https://github.com/harisama1/may-anh-stm32h7/milestone/26)

Phase 3 models on the NPU; TrustZone-M and ST secure boot chain.

| # | Type | Task |
|---|---|---|
| [#332](https://github.com/harisama1/may-anh-stm32h7/issues/332) | study | P4 Ch.05 – NPU Neural-ART: chạy mô hình Phase 3 nhanh hơn nhiều lần |
| [#333](https://github.com/harisama1/may-anh-stm32h7/issues/333) | build | P4 L5.1 – Mô hình nhận diện cảnh (lõi) |
| [#334](https://github.com/harisama1/may-anh-stm32h7/issues/334) | build | P4 L5.2 – Phát hiện mặt mỗi frame (lõi) |
| [#335](https://github.com/harisama1/may-anh-stm32h7/issues/335) | build | P4 L5.3 – Bảng so sánh (lõi) |
| [#338](https://github.com/harisama1/may-anh-stm32h7/issues/338) | study | P4 Ch.06 – Bảo mật: TrustZone-M và chuỗi secure boot trên STM32N6 |
| [#339](https://github.com/harisama1/may-anh-stm32h7/issues/339) | build | P4 L6.1 – TrustZone tối thiểu (lõi) |
| [#340](https://github.com/harisama1/may-anh-stm32h7/issues/340) | build | P4 L6.2 – Dịch vụ khoá (lõi) |
| [#341](https://github.com/harisama1/may-anh-stm32h7/issues/341) | build | P4 L6.3 – Secure boot của ST (lõi, cẩn thận) |
| [#342](https://github.com/harisama1/may-anh-stm32h7/issues/342) | build | P4 L6.4 – Bảng so sánh (lõi) |

### [P4-M5 N6 PCB (Ch.07)](https://github.com/harisama1/may-anh-stm32h7/milestone/27)

SoM vs chip-down, BGA, 6 layers, multi-rail power, MIPI routing, PCBA.

| # | Type | Task |
|---|---|---|
| [#343](https://github.com/harisama1/may-anh-stm32h7/issues/343) | study | P4 Ch.07 – PCB cho STM32N6: BGA, 6 lớp, nguồn nhiều rail, MIPI |
| [#344](https://github.com/harisama1/may-anh-stm32h7/issues/344) | build | P4 L7.1 – Đọc thiết kế tham chiếu (lõi) |
| [#345](https://github.com/harisama1/may-anh-stm32h7/issues/345) | build | P4 L7.2 – Chọn A/B/C (lõi) |
| [#346](https://github.com/harisama1/may-anh-stm32h7/issues/346) | build | P4 L7.3 – Thiết kế theo quy trình Phase 2 (lõi) |
| [#347](https://github.com/harisama1/may-anh-stm32h7/issues/347) | build | P4 L7.4 – Bring-up BGA (lõi) |

### [P4-M6 Capstone v2 & final report (Ch.08)](https://github.com/harisama1/may-anh-stm32h7/milestone/28)

Camera v2 + H7 vs N6 comparison table; final project report.

| # | Type | Task |
|---|---|---|
| [#348](https://github.com/harisama1/may-anh-stm32h7/issues/348) | build | P4 Capstone Phase 4: camera v2 on STM32N6 (Ch.08) (capstone) |
| [#349](https://github.com/harisama1/may-anh-stm32h7/issues/349) | build | P4 Final project report |

### [P4-B Breadth path (all non-core labs)](https://github.com/harisama1/may-anh-stm32h7/milestone/29)

Every non-core lab from Phase 4 chapters.

| # | Type | Task |
|---|---|---|
| [#309](https://github.com/harisama1/may-anh-stm32h7/issues/309) | build | P4 L0.4 – [Rộng] So sánh với Linux SoC |
| [#319](https://github.com/harisama1/may-anh-stm32h7/issues/319) | build | P4 L2.4 – Đo |
| [#325](https://github.com/harisama1/may-anh-stm32h7/issues/325) | build | P4 L3.5 – [Rộng] Tuning |
| [#331](https://github.com/harisama1/may-anh-stm32h7/issues/331) | build | P4 L4.5 – Băng thông thẻ (rộng) |
| [#336](https://github.com/harisama1/may-anh-stm32h7/issues/336) | build | P4 L5.4 – Sửa mô hình cho NPU (rộng) |
| [#337](https://github.com/harisama1/may-anh-stm32h7/issues/337) | build | P4 L5.5 – [Rộng] Mô hình lớn hơn |
