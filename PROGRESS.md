# Progress

**Project:** Camera on STM32H7 (v2: STM32N6)  
**Current phase:** Phase 1 — firmware on modules  
**Current milestone:** P1-S1 Board and ST-Link (#365–#369), in parallel with P1-M0 (#2, #4, #5)  
**Near goal (R14.10):** run B0 (S4.5, #385) — LED blink + UART on the H750 — as soon as possible  
**Active task:** #365 S1.1 (docs/tu_hoc/S1-board-va-st-link.md), not started  
**Next step:** self-study S1 → S5 (27 one-hour units, docs/tu_hoc/README.md); ends with B0–B3 and the M1 capstone

## Environment (R9.3)
| Item | Version |
|---|---|
| OS | Ubuntu 26.04.1 LTS |
| Toolchain | Arm GNU Toolchain 14.3.Rel1 (arm-none-eabi) |
| Debug/flash | xPack OpenOCD 0.12.0-7; stm32flash (git); dfu-util 0.11; STM32CubeProgrammer — not installed |
| IDE | VS Code + CMake Tools 1.25.10 + Cortex-Debug 1.12.1; STM32CubeMX — not installed |
| Logic analyzer | PulseView 0.4.2 (fx2lafw) |
| Board | FANKE FK STM32H750VBT6 V1.1 |
| MCU | STM32H750VBT6, silicon revision **unknown** (read DBGMCU_IDCODE: rev Y = 400 MHz, rev V = 480 MHz) |
| Key docs | RM0433 Rev 9; DS12556 (STM32H750VB) Rev 8; AN2606 Rev 71; AN3155 Rev 22; AN3156 Rev 19 |
| Missing docs | Board schematic, STM32H750 errata, PM0253, AN4839/AN4838/AN4891, AN5020, OV5640 datasheet (see datasheets/README.md §5) |

## Phases
| Phase | Milestones | Status |
|---|---|---|
| 1. Firmware on modules | P1-M0, P1-S1…S5, P1-M2…M6 (PLAN.md; M3–M6 = capstone only until started) | guides written, learning not started |
| 2. Own PCB (H723 or H750 + SDRAM, 4 layers) | P2 placeholder | guides written (still H723) |
| 3. Image processing & AI | P3 placeholder | guides written |
| 4. v2 on STM32N6 | P4 placeholder | guides written |

## Prerequisite map (R14.2, L5)
Chapter level: `docs/img/p1-thu-tu-chuong.drawio.png`. Concept status is filled after the placement check.

| Concept | Depends on | Status (unknown / learning / mastered) |
|---|---|---|

## Misconceptions (R5.4)
| Date | What I thought | Correct mechanism | Source | Re-audited |
|---|---|---|---|---|
| 2026-12-10 | With an internal pull-up and the button pressed, current flows from 3V3 *into* the pin | Current flows 3V3 → internal R_PU → *out of* PA0 → button → GND; the input stage itself takes ~0 A (only leakage) | DS12556 Table 48 p.127 (R_PU 30/40/50 kΩ, I_lkg) | no |

## Session notes
- 2026-12-07: learning rules v1.2 applied to this repo (LOCAL_RULES.md L1–L10); PLAN.md proposed.
- 2026-12-07: full plan created on GitHub: 29 milestones, 349 issues (#1–#349); PLAN.md regenerated as index.
- 2026-12-10: RULES v1.3 (learning-rules d93357a): placement check retired; learning = reading units (≤30 min, beginner source then vendor pages) checked afterwards. Added milestone P1-F Foundations from zero, #350–#364; prerequisites linked on #6, #11, #19, #26, #34, #147–#149; #1 closed.
- 2026-12-10: RULES v1.4. Learner declared known: basic electronics, C with pointers/structs, MCU via Arduino/ESP32. Near goal = B0. F1 audit stopped (declared known); one confirmation question per group.
- 2026-12-10: known groups confirmed (one question each): F1–F4 and F5–F9 closed; F11/F12/F15 kept open for register-level parts. Started F10.
- 2026-12-11: plan condensed: 310 tickets closed as not planned (51 chapter-study, 99 breadth, 125 Phase 2–4 detail, 32 M3–M6 labs, 3 duplicates); 19 milestones closed; Phases 2–4 are placeholders; M1 = B0–B3 path; 44 open tickets. PLAN.md now rendered live from GitHub.
- 2026-12-19: learner asked for self-study units instead of taught lessons, in the linux-code-learning format, about 1 h each. Wrote docs/tu_hoc (S1–S5, 27 units) covering P1-F and P1-M1. GitHub: 5 milestones and 27 tickets (#365–#391) replace the 15 open tickets of P1-F and P1-M1.
