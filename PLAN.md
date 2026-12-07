# Plan — PROPOSED (not yet on GitHub)

Status: **draft for learner approval** (RULES.md R8.1). After approval, the agent creates the labels and
milestones, plus the issues for M0 and M1 only. Issues for each later milestone are created when that
milestone starts, so the tracker holds no stale tickets.

Labels: `phase:1-modules`, `phase:2-pcb`, `phase:3-imaging`, `phase:4-n6`, `type:study`, `type:build`.

## Phase 1 — Firmware on modules

Chapters are in `docs/phase1/`. Lab IDs (L0.1 …) are the core-path labs. Gates G1–G5 come from
`docs/phase1/README.md` §2.

### M0 Setup & baseline
| # | Type | Task | Done when |
|---|---|---|---|
| 1 | study | Placement check (R14.1): 10 scenario questions over C, MCU basics and electronics | Answers graded; gaps marked in the PROGRESS.md concept table |
| 2 | build | Fill the environment table: install CubeProgrammer + CubeMX, read DBGMCU_IDCODE → silicon revision | PROGRESS.md Environment complete, IDCODE evidence in nhat_ky |
| 3 | study | Get the missing priority-1/2 documents into `datasheets/` (schematic, errata, PM0253, AN4839/4838/4891, AN5020, OV5640) | datasheets/README.md §5 rows moved up |
| 4 | build | Verify the remaining `[CHƯA KIỂM]` facts in Phase 1 against the PDFs (agent proposes, learner spot-checks R13.6) | 0 `[CHƯA KIỂM]` in docs/phase1, page citations added, errors logged in ERRATA.md |

### M1 Foundations — Ch.00, 01, 01b, 02, 03 + bootloader lab B0–B3
| # | Type | Task |
|---|---|---|
| 5 | study | Ch.00 board, pin map, measurement tools, logbook |
| 6 | build | L0.1–L0.4 pin map + logic analyzer first capture |
| 7 | build | Bootloader lab B0: blink + UART printf (own CMake project) |
| 8 | study | Ch.01 compile, link, startup, linker script |
| 9 | build | L1.1, L1.2 |
| 10 | study | Ch.01b C for embedded |
| 11 | build | L1b.1–L1b.3 |
| 12 | study | Ch.02 memory map, bus matrix, cache, MPU, TCM, QUADSPI |
| 13 | build | L2.1–L2.3 |
| 14 | study | Ch.03 clock tree, debug, HardFault, RTC |
| 15 | build | L3.1, L3.3, L3.6 |
| 16 | build | Bootloader lab B1: read BOOT_ADD0/1 option bytes |
| 17 | build | Bootloader lab B2: Python AN3155 host talking to ROM bootloader |
| 18 | build | Bootloader lab B3: flash via USB DFU with dfu-util |
| 19 | build | **Capstone M1** (R7.4): from an empty folder, build + flash over 3 paths (ST-Link, UART ROM, USB DFU), explain map file and boot address with page citations |

### M2 Gate G1 — pin map proven: Ch.04, 05, 06 (to L6.2)
Study + build tickets per chapter (L4.1, L4.3, L5.1, L5.2, L5.4, L5.5, L6.1, L6.2). Capstone: first frame from
OV5640 into RAM, pin map confirmed by measurement.

### M3 Capture pipeline: Ch.06 (rest), 07, 08
L6.4, L6.5, L7.1–L7.4, L8.2–L8.5. Capstone: live preview on LCD + raw frame saved to SD.

### M4 Gate G2 — measurements: Ch.08 latency, Ch.14 power
L8 SD write-latency histogram, L14.1–L14.4, L14.6. Capstone: current table per mode + latency histogram (feeds
the Phase 2 power/SDRAM decisions).

### M5 Gate G4 — stable firmware base: Ch.09, 10, 11, 12
L9.1, L9.4, L10.1–L10.3, L11.1–L11.3, L12.1, L12.3. Capstone: still JPEG + MJPEG AVI + USB MSC working together.

### M6 Gate G5 — PCB-ready firmware: Ch.13, 15, 16 + bootloader lab B4–B5
L13.1–L13.6, L15.1, L15.4, B4, B5, Ch.16 capstone (camera firmware v0.1 with the full verification chain).

## Phases 2–4
Milestones are defined when Phase 1 reaches G1 (Phase 2 needs G1/G2 data). Before Phase 2 starts, decide the
PCB chip (H723ZG vs H750ZB) and update docs/phase2 to match (ERRATA entry 2026-12-06).
