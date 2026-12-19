# Plan — milestones and open tasks

Generated from GitHub by `python3 tools/render_plan.py`. **GitHub Issues are the source of truth.**

Condensed on 2026-12-11 (RULES v1.5, R14.9–R14.10): only the near milestones have detailed tickets.
Later milestones keep their gate/capstone ticket; their lab tickets and reading units are created
just-in-time from the chapter guides when the milestone starts. Phases 2–4 are placeholders.

Open: 14 milestones, 56 issues.

## [P1-M0 Setup & baseline](https://github.com/harisama1/may-anh-stm32h7/milestone/1)

Environment, missing documents, verify [CHƯA KIỂM], buy parts. (Placement check #1 retired by RULES v1.3.)

| # | Type | Task |
|---|---|---|
| [#2](https://github.com/harisama1/may-anh-stm32h7/issues/2) | build | P1 Complete the environment table (R9.3) |
| [#4](https://github.com/harisama1/may-anh-stm32h7/issues/4) | build | P1 Verify remaining [CHƯA KIỂM] facts in Phase 1 (L3) |
| [#5](https://github.com/harisama1/may-anh-stm32h7/issues/5) | build | P1 Buy and check Phase 1 parts (BOM) |

## [P1-S1 Board and ST-Link](https://github.com/harisama1/may-anh-stm32h7/milestone/31)

Own the link between PC and chip. No C code yet. 5 units of about 1 h. Text: docs/tu_hoc/S1-board-va-st-link.md

| # | Type | Task |
|---|---|---|
| [#365](https://github.com/harisama1/may-anh-stm32h7/issues/365) | read | S1.1 Find the LED, BOOT0 and UART pins |
| [#366](https://github.com/harisama1/may-anh-stm32h7/issues/366) | read | S1.2 Connect ST-Link and read the chip ID |
| [#367](https://github.com/harisama1/may-anh-stm32h7/issues/367) | read | S1.3 Memory map |
| [#368](https://github.com/harisama1/may-anh-stm32h7/issues/368) | read | S1.4 Why a peripheral needs its clock |
| [#369](https://github.com/harisama1/may-anh-stm32h7/issues/369) | build | S1.5 Capstone: light the LED without code (capstone) |

## [P1-S2 From C source to a running program](https://github.com/harisama1/may-anh-stm32h7/milestone/32)

Build a program from an empty folder and know where every byte goes. 6 units of about 1 h. Text: docs/tu_hoc/S2-tu-c-toi-chip.md

| # | Type | Task |
|---|---|---|
| [#370](https://github.com/harisama1/may-anh-stm32h7/issues/370) | read | S2.1 volatile and compiler optimisation |
| [#371](https://github.com/harisama1/may-anh-stm32h7/issues/371) | read | S2.2 Sections: .text, .data, .bss |
| [#372](https://github.com/harisama1/may-anh-stm32h7/issues/372) | read | S2.3 Linker script |
| [#373](https://github.com/harisama1/may-anh-stm32h7/issues/373) | read | S2.4 Vector table and startup code |
| [#374](https://github.com/harisama1/may-anh-stm32h7/issues/374) | read | S2.5 Flash and debug with GDB |
| [#375](https://github.com/harisama1/may-anh-stm32h7/issues/375) | build | S2.6 Capstone: a program from an empty folder (capstone) |

## [P1-S3 GPIO and time](https://github.com/harisama1/may-anh-stm32h7/milestone/33)

First half of B0: an LED at exactly 2 Hz, proven by measurement. 5 units of about 1 h. Text: docs/tu_hoc/S3-gpio-va-thoi-gian.md

| # | Type | Task |
|---|---|---|
| [#376](https://github.com/harisama1/may-anh-stm32h7/issues/376) | read | S3.1 Light the LED from C |
| [#377](https://github.com/harisama1/may-anh-stm32h7/issues/377) | read | S3.2 SysTick: counting milliseconds |
| [#378](https://github.com/harisama1/may-anh-stm32h7/issues/378) | read | S3.3 BSRR and the lost-update bug |
| [#379](https://github.com/harisama1/may-anh-stm32h7/issues/379) | read | S3.4 Measure with a logic analyzer |
| [#380](https://github.com/harisama1/may-anh-stm32h7/issues/380) | build | S3.5 Capstone: two independent rates (capstone) |

## [P1-S4 UART](https://github.com/harisama1/may-anh-stm32h7/milestone/34)

Second half of B0: the chip talks to the PC. 5 units of about 1 h. Text: docs/tu_hoc/S4-uart.md

| # | Type | Task |
|---|---|---|
| [#381](https://github.com/harisama1/may-anh-stm32h7/issues/381) | read | S4.1 UART frame |
| [#382](https://github.com/harisama1/may-anh-stm32h7/issues/382) | read | S4.2 Send one character |
| [#383](https://github.com/harisama1/may-anh-stm32h7/issues/383) | read | S4.3 TXE flag and sending strings |
| [#384](https://github.com/harisama1/may-anh-stm32h7/issues/384) | read | S4.4 printf over UART |
| [#385](https://github.com/harisama1/may-anh-stm32h7/issues/385) | build | S4.5 Capstone: B0, LED and UART console (capstone) |

## [P1-S5 Boot, and flashing without ST-Link](https://github.com/harisama1/may-anh-stm32h7/milestone/35)

Flash the same binary over ST-Link, UART and USB. 6 units of about 1 h. Text: docs/tu_hoc/S5-boot-va-nap.md

| # | Type | Task |
|---|---|---|
| [#386](https://github.com/harisama1/may-anh-stm32h7/issues/386) | read | S5.1 Where the chip boots from |
| [#387](https://github.com/harisama1/may-anh-stm32h7/issues/387) | read | S5.2 Flash over UART with stm32flash |
| [#388](https://github.com/harisama1/may-anh-stm32h7/issues/388) | read | S5.3 Handshake with the ROM bootloader |
| [#389](https://github.com/harisama1/may-anh-stm32h7/issues/389) | read | S5.4 Get and Get ID commands |
| [#390](https://github.com/harisama1/may-anh-stm32h7/issues/390) | read | S5.5 Flash over USB (DFU) |
| [#391](https://github.com/harisama1/may-anh-stm32h7/issues/391) | build | S5.6 Capstone: three ways to flash (capstone) |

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
