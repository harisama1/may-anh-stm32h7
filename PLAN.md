# Plan — milestones and open tasks

Generated from GitHub by `python3 tools/render_plan.py`. **GitHub Issues are the source of truth.**

Condensed on 2026-12-11 (RULES v1.5, R14.9–R14.10): only the near milestones have detailed tickets.
Later milestones keep their gate/capstone ticket; their lab tickets and reading units are created
just-in-time from the chapter guides when the milestone starts. Phases 2–4 are placeholders.

Open: 11 milestones, 44 issues.

## [P1-M0 Setup & baseline](https://github.com/harisama1/may-anh-stm32h7/milestone/1)

Environment, missing documents, verify [CHƯA KIỂM], buy parts. (Placement check #1 retired by RULES v1.3.)

| # | Type | Task |
|---|---|---|
| [#2](https://github.com/harisama1/may-anh-stm32h7/issues/2) | build | P1 Complete the environment table (R9.3) |
| [#4](https://github.com/harisama1/may-anh-stm32h7/issues/4) | build | P1 Verify remaining [CHƯA KIỂM] facts in Phase 1 (L3) |
| [#5](https://github.com/harisama1/may-anh-stm32h7/issues/5) | build | P1 Buy and check Phase 1 parts (BOM) |

## [P1-F Foundations from zero](https://github.com/harisama1/may-anh-stm32h7/milestone/30)

Reading units for absolute basics (RULES.md R14.5–R14.9): electronics, numbers, C, MCU model, GPIO, build, clocks, UART. Each unit: one concept, ≤30 min, beginner source then vendor pages, then scenario questions and a small task. Required before P1-M1.

| # | Type | Task |
|---|---|---|
| [#359](https://github.com/harisama1/may-anh-stm32h7/issues/359) | read | P1 F10 – volatile and compiler optimisation |
| [#360](https://github.com/harisama1/may-anh-stm32h7/issues/360) | read | P1 F11 – What a microcontroller is; memory map; memory-mapped registers |
| [#361](https://github.com/harisama1/may-anh-stm32h7/issues/361) | read | P1 F12 – GPIO: input/output modes and the MODER, ODR, BSRR registers |
| [#362](https://github.com/harisama1/may-anh-stm32h7/issues/362) | read | P1 F13 – From source to running program: compile, link, .elf and .bin, linker script |
| [#363](https://github.com/harisama1/may-anh-stm32h7/issues/363) | read | P1 F14 – Clocks: internal RC, crystal, PLL; why a peripheral needs its clock enabled |
| [#364](https://github.com/harisama1/may-anh-stm32h7/issues/364) | read | P1 F15 – UART: asynchronous serial, baud rate, 8N1, TX/RX crossing |

## [P1-M1 Flash & boot basics (B0–B3)](https://github.com/harisama1/may-anh-stm32h7/milestone/2)

Shortest path from an empty folder to flashing three ways: pin map/SWD, B0 blink+UART, map file, B1 option bytes, B2 UART ROM bootloader, B3 USB DFU. Needs P1-F reading units F10–F15.

| # | Type | Task |
|---|---|---|
| [#8](https://github.com/harisama1/may-anh-stm32h7/issues/8) | build | P1 L0.2 – Lập bảng pin map |
| [#9](https://github.com/harisama1/may-anh-stm32h7/issues/9) | build | P1 L0.3 – Kiểm tra SWD và nguồn |
| [#10](https://github.com/harisama1/may-anh-stm32h7/issues/10) | build | P1 L0.4 – Logic analyzer |
| [#13](https://github.com/harisama1/may-anh-stm32h7/issues/13) | build | P1 L1.2 – Đọc map file (lõi) |
| [#147](https://github.com/harisama1/may-anh-stm32h7/issues/147) | build | P1 B0 – Project đầu tiên: blink + UART |
| [#148](https://github.com/harisama1/may-anh-stm32h7/issues/148) | build | P1 B1 – Boot đọc từ đâu: đọc option byte bằng code |
| [#149](https://github.com/harisama1/may-anh-stm32h7/issues/149) | build | P1 B2 – Nói chuyện với ROM bootloader qua UART |
| [#150](https://github.com/harisama1/may-anh-stm32h7/issues/150) | build | P1 B3 – Nạp qua USB-C (DFU) |
| [#153](https://github.com/harisama1/may-anh-stm32h7/issues/153) | build | P1 Capstone M1: flash three ways from an empty folder (capstone) |

## [P1-M2 Core MCU + gate G1 (Ch.02–06a)](https://github.com/harisama1/may-anh-stm32h7/milestone/3)

After B0–B3: clocks, fault handler, cache/MPU, QSPI, RTC, C traps; then buttons, OV5640 power/SCCB, first frame (gate G1). Reading units are created just-in-time.

| # | Type | Task |
|---|---|---|
| [#20](https://github.com/harisama1/may-anh-stm32h7/issues/20) | build | P1 L1b.1 – Thứ tự byte và padding (lõi) |
| [#21](https://github.com/harisama1/may-anh-stm32h7/issues/21) | build | P1 L1b.2 – Bẫy số nguyên (lõi) |
| [#22](https://github.com/harisama1/may-anh-stm32h7/issues/22) | build | P1 L1b.3 – float vs double vs fixed-point (lõi) |
| [#27](https://github.com/harisama1/may-anh-stm32h7/issues/27) | build | P1 L2.1 – Benchmark bộ nhớ (lõi) |
| [#28](https://github.com/harisama1/may-anh-stm32h7/issues/28) | build | P1 L2.2 – Tái hiện lỗi cache rồi sửa bằng 5 cách (lõi) |
| [#29](https://github.com/harisama1/may-anh-stm32h7/issues/29) | build | P1 L2.3 – MPU: stack guard và chống thực thi (lõi) |
| [#33](https://github.com/harisama1/may-anh-stm32h7/issues/33) | build | P1 L2.7 – Flash ngoài qua QUADSPI (lõi trên H750) |
| [#35](https://github.com/harisama1/may-anh-stm32h7/issues/35) | build | P1 L3.1 – Clock tay và đo bằng MCO (lõi) |
| [#37](https://github.com/harisama1/may-anh-stm32h7/issues/37) | build | P1 L3.3 – Fault handler đầy đủ (lõi) |
| [#40](https://github.com/harisama1/may-anh-stm32h7/issues/40) | build | P1 L3.6 – Đồng hồ thời gian thực (RTC), cần cho EXIF và tên file (lõi) |
| [#42](https://github.com/harisama1/may-anh-stm32h7/issues/42) | build | P1 L4.1 – Đo dội phím (lõi) |
| [#44](https://github.com/harisama1/may-anh-stm32h7/issues/44) | build | P1 L4.3 – Bảy cách chống dội (lõi: C; rộng: tất cả) |
| [#48](https://github.com/harisama1/may-anh-stm32h7/issues/48) | build | P1 L5.1 – Nguồn và trình tự bật (lõi) |
| [#49](https://github.com/harisama1/may-anh-stm32h7/issues/49) | build | P1 L5.2 – Đọc chip ID bằng 5 cách SCCB (lõi: A, D; rộng: B, C, E) |
| [#51](https://github.com/harisama1/may-anh-stm32h7/issues/51) | build | P1 L5.4 – Ghi bảng khởi tạo và kiểm chứng (lõi) |
| [#52](https://github.com/harisama1/may-anh-stm32h7/issues/52) | build | P1 L5.5 – Test pattern (lõi) |
| [#56](https://github.com/harisama1/may-anh-stm32h7/issues/56) | build | P1 L6.1 – Snapshot QVGA RGB565 + test pattern (lõi) |
| [#57](https://github.com/harisama1/may-anh-stm32h7/issues/57) | build | P1 L6.2 – Bắt overrun có chủ đích (lõi) |
| [#154](https://github.com/harisama1/may-anh-stm32h7/issues/154) | build | P1 Capstone M2 (gate G1): first OV5640 frame, pin map proven (capstone) |

## [P1-M3 Capture pipeline (Ch.06b–08)](https://github.com/harisama1/may-anh-stm32h7/milestone/4)

Continuous DCMI/DMA, JPEG mode, LCD over FMC, SD card + FatFs. Condensed 2026-12-11: only the capstone/gate ticket is open; lab tickets are recreated from the chapter when this milestone starts.

| # | Type | Task |
|---|---|---|
| [#155](https://github.com/harisama1/may-anh-stm32h7/issues/155) | build | P1 Capstone M3: live preview + raw frame to SD (capstone) |

## [P1-M4 Gate G2: measurements (SD latency, power)](https://github.com/harisama1/may-anh-stm32h7/milestone/5)

SD write-latency histogram and current table per mode. Opens Phase 2 gate G2. Condensed 2026-12-11: only the capstone/gate ticket is open; lab tickets are recreated from the chapter when this milestone starts.

| # | Type | Task |
|---|---|---|
| [#156](https://github.com/harisama1/may-anh-stm32h7/issues/156) | build | P1 Capstone M4 (gate G2): current table + SD latency histogram (capstone) |

## [P1-M5 Gate G4: stable firmware base (Ch.09–12)](https://github.com/harisama1/may-anh-stm32h7/milestone/6)

Software architecture, still JPEG, MJPEG AVI, USB. Gate G4. Condensed 2026-12-11: only the capstone/gate ticket is open; lab tickets are recreated from the chapter when this milestone starts.

| # | Type | Task |
|---|---|---|
| [#157](https://github.com/harisama1/may-anh-stm32h7/issues/157) | build | P1 Capstone M5 (gate G4): JPEG still + MJPEG AVI + USB MSC together (capstone) |

## [P1-M6 Gate G5: PCB-ready firmware (Ch.13, 15, 16, B4–B5)](https://github.com/harisama1/may-anh-stm32h7/milestone/7)

Bootloader, reliability and testing, capstone v0.1, Phase 1 report. Gate G5. Condensed 2026-12-11: only the capstone/gate ticket is open; lab tickets are recreated from the chapter when this milestone starts.

| # | Type | Task |
|---|---|---|
| [#151](https://github.com/harisama1/may-anh-stm32h7/issues/151) | build | P1 B4 – App tự nhảy vào ROM bootloader (không bấm BOOT0) |
| [#152](https://github.com/harisama1/may-anh-stm32h7/issues/152) | build | P1 B5 – Bootloader riêng |
| [#158](https://github.com/harisama1/may-anh-stm32h7/issues/158) | build | P1 Capstone Phase 1: camera firmware v0.1 (Ch.16) (capstone) |
| [#159](https://github.com/harisama1/may-anh-stm32h7/issues/159) | build | P1 Phase 1 report |

## [P2 PCB (placeholder)](https://github.com/harisama1/may-anh-stm32h7/milestone/9)

Phase 2 collapsed on 2026-12-11. Tickets are created from docs/phase2 when Phase 1 reaches G1/G2.

_No open tickets yet (created when the milestone starts)._

## [P3 Imaging & AI (placeholder)](https://github.com/harisama1/may-anh-stm32h7/milestone/17)

Phase 3 collapsed on 2026-12-11. Tickets are created from docs/phase3 when Phase 2 is done.

_No open tickets yet (created when the milestone starts)._

## [P4 STM32N6 v2 (placeholder)](https://github.com/harisama1/may-anh-stm32h7/milestone/23)

Phase 4 collapsed on 2026-12-11. Tickets are created from docs/phase4 when Phase 3 is done.

_No open tickets yet (created when the milestone starts)._
