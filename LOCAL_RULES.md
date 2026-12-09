# Local Rules — may-anh-stm32h7 (camera)

Overrides and additions to [`.rules/RULES.md`](.rules/RULES.md) for this repo only.
Agreed with the learner on 2026-12-07.

- **L1** (overrides R1.2) Lesson documents under `docs/` stay in **Vietnamese**, matching
  the existing guides. These are written in **English**: `PROGRESS.md`, `ERRATA.md`,
  `PLAN.md`, issues, PRs, commit messages and code comments.
- **L2** (overrides R13.2) The source folder is `datasheets/`, not `refs/`. PDFs are
  git-ignored. `datasheets/README.md` is the source index (file, document, revision,
  where to get it, chapters that use it). The agent opens these PDFs before citing them.
- **L3** (extends R13.1) The existing tag `[CHƯA KIỂM]` in `docs/` means
  "unverified", the same as `[MEMORY]`. When a fact is verified, replace the tag with a
  page citation. Any new text uses the R13.1 labels.
- **L4** (overrides R14.4) The glossary is `docs/phase1/thuat_ngu.md` (English term →
  Vietnamese explanation), not a table in PROGRESS.md. New terms go there.
- **L5** (extends R14.2) The chapter-level prerequisite map is
  `docs/img/p1-thu-tu-chuong.drawio.png`. A concept-level map for a chapter is drawn
  only when the learner says a chapter feels like it skips steps (R14.5, R14.8).
- **L6** Lab answers, measurements and screenshots go in `phase1_module/nhat_ky/`, one
  file per lab. The PR links to them as test evidence (R8.3).
- **L7** Phase 1 uses **only plug-in modules and DIP parts**: no bare SMD chips, no
  soldering adapters. Bare chips belong to Phase 2.
- **L8** The Phase 1 chip is **STM32H750VBT6** on the FANKE FK STM32H750VBT6 V1.1 board.
  Cite RM0433 and DS12556. Cite RM0468 (H723) only when comparing with the Phase 2 option.
- **L9** After the agent edits `docs/**/*.md`, it rebuilds the matching `.docx` with
  `tools/build_docs.sh`. These are non-exercise files (R2.4).
- **L10** This repo is **public**. Never commit personal paths, e-mail addresses or
  vendor PDFs (R12).
