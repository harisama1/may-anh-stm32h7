# Errata (RULES.md R13.5)

Errors found in agent-written explanations, citations, reviews and guides. Never fixed silently.
Entries before 2026-12-07 are back-filled from earlier review notes: the "Claimed" wording is reconstructed, not quoted.

| Date | Claimed | Correct | Source | Affected |
|---|---|---|---|---|
| 2026-11-29 | DMA double-buffer mode switches buffers per partial transfer | DBM switches to the other memory address when a **full** buffer (NDTR reaches 0) completes | RM0433 DMA chapter, double-buffer mode — page cite to be added (L3) | docs/phase1/06_dcmi_dma.md |
| 2026-11-29 | SRAM4 cannot be reached by BDMA (relation stated in reverse) | SRAM4 (D3 domain) is the **only** memory BDMA can reach | RM0433 bus matrix / BDMA chapter — page cite to be added (L3) | docs/phase1/02, 06 |
| 2026-11-29 | DMA2D cannot feed an 8080 LCD | DMA2D can write to an 8080 LCD through FMC if the RS/DC line is mapped to a high FMC address line | RM0433 FMC + DMA2D chapters — page cite to be added (L3) | docs/phase1/07_hien_thi_lcd.md |
| 2026-12-06 | Phase 1 dev board is FK723M1-ZGT6 (STM32H723ZGT6) | The learner's board is FANKE FK STM32H750VBT6 V1.1 (STM32H750VBT6, LQFP100, 128 KB flash). Phase 1 docs, BOM and requirements were updated to H750; Phase 2 docs still assume H723 | Board marking; DS12556 Rev 8 | docs/00_yeu_cau.md, docs/phase1/*, BOM |
