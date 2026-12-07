#!/usr/bin/env python3
"""Build the full ticket plan (milestones + issues) from the chapter files.

Output: tools/plan.json (consumed by tools/create_issues.py) and PLAN.md.
Labs are parsed from '### L<n>.<m> – title' headings; bootloader lab steps from '## B<n>.' headings.
"""
import json, re, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
REPO = "https://github.com/harisama1/may-anh-stm32h7/blob/main/"

BUILD_CHECKLIST = """## Stage checklist (RULES.md R8.3)
- [ ] Requirement + pass criteria agreed
- [ ] Analysis: approaches listed with sources (R7.2)
- [ ] Decision recorded (short ADR in a comment)
- [ ] Pre-impl audit passed (R5.3)
- [ ] Implemented by learner on branch `task/<issue#>-<slug>` (R2.1)
- [ ] Review comments resolved (R6)
- [ ] Unit test evidence in `phase1_module/nhat_ky/` or PR (L6)
- [ ] System test evidence meets pass criteria
- [ ] Final review approved
- [ ] Merged by learner, PROGRESS.md updated
"""

STUDY_CHECKLIST = """## Stage checklist (RULES.md R8.2)
- [ ] Requirement: what must be understood (sections 1–3 of the chapter)
- [ ] Learn: definitions with exact sources from `datasheets/` (R3, R4, R13)
- [ ] New terms added to the glossary (L4)
- [ ] Audit: the chapter's self-check questions answered in the logbook and graded (R5)
- [ ] Misconceptions recorded in PROGRESS.md (R5.4)
"""


def chapter_title(path):
    first = path.read_text(encoding="utf-8").splitlines()[0]
    return re.sub(r"^#\s*", "", first).strip()


def labs(path, head=r"^### (L\d+b?\.\d+)\s*[–-]\s*(.+)$"):
    """Yield (id, title, body) for each lab section."""
    lines = path.read_text(encoding="utf-8").splitlines()
    out, cur = [], None
    for ln in lines:
        m = re.match(head, ln)
        if m:
            if cur:
                out.append(cur)
            cur = [m.group(1), m.group(2).strip(), []]
            continue
        if cur and re.match(r"^#{1,3} ", ln):
            out.append(cur)
            cur = None
            continue
        if cur:
            cur[2].append(ln)
    if cur:
        out.append(cur)
    return [(i, t, "\n".join(b).strip()) for i, t, b in out]


def is_core_by_heading(title):
    t = title.lower()
    if t.startswith("[rộng]") or "[dự án khác]" in t or "[nâng cao]" in t or t.startswith("(rộng"):
        return False
    return "lõi" in t


def expand(spec):
    """'L4.1, L4.3, L1b.1–L1b.3' -> set of ids."""
    ids = set()
    for part in re.split(r",\s*", spec):
        part = part.strip()
        m = re.match(r"(L\d+b?)\.(\d+)\s*[–-]\s*L\d+b?\.(\d+)", part)
        if m:
            for k in range(int(m.group(2)), int(m.group(3)) + 1):
                ids.add(f"{m.group(1)}.{k}")
        elif re.match(r"L\d+b?\.\d+$", part):
            ids.add(part)
    return ids


# Phase 1 core list comes from the README table (gate path).
P1_CORE = set()
for ln in (DOCS / "phase1/README.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"^\| (\d+b?) \| .*\| (L[^|]+) \|$", ln)
    if m:
        P1_CORE |= expand(m.group(2))

milestones = []   # (key, title, description)
issues = []       # dict(title, body, labels, milestone)


def ms(key, title, desc):
    milestones.append({"key": key, "title": title, "description": desc})


def study(phase, ch_file, milestone, extra=""):
    p = DOCS / ch_file
    title = chapter_title(p)
    issues.append({
        "title": f"[study] P{phase} {title}",
        "labels": [f"phase:{PH[phase]}", "type:study"],
        "milestone": milestone,
        "body": f"Chapter: [{ch_file}]({REPO}docs/{ch_file})\n\n"
                f"Read sections 1–3 (goals, principles, approaches) and section 5 (advanced) as interest allows. "
                f"The self-check section is the audit.{extra}\n\n{STUDY_CHECKLIST}",
    })


def build(phase, lab_id, lab_title, body, src, milestone, core, extra_labels=()):
    crit = [ln for ln in body.splitlines() if re.match(r"\*\*(Đạt|Bảng|Câu hỏi|Kết quả)", ln)]
    crit_md = "\n".join(f"- {c}" for c in crit) or "- Define measurable criteria in the Requirement stage (R7.3)."
    issues.append({
        "title": f"[build] P{phase} {lab_id} – {lab_title}",
        "labels": [f"phase:{PH[phase]}", "type:build", "path:core" if core else "path:breadth", *extra_labels],
        "milestone": milestone,
        "body": f"Lab **{lab_id}** in [{src}]({REPO}{src}).\n\n"
                f"## Pass criteria (from the guide, R7.3)\n{crit_md}\n\n"
                f"<details><summary>Lab text from the guide</summary>\n\n{body}\n\n</details>\n\n{BUILD_CHECKLIST}",
    })


def custom(phase, kind, title, body, milestone, extra_labels=()):
    issues.append({
        "title": f"[{kind}] P{phase} {title}",
        "labels": [f"phase:{PH[phase]}", f"type:{kind}", *extra_labels],
        "milestone": milestone,
        "body": body + "\n\n" + (BUILD_CHECKLIST if kind == "build" else STUDY_CHECKLIST),
    })


PH = {1: "1-modules", 2: "2-pcb", 3: "3-imaging", 4: "4-n6"}

# ---------------- Phase 1 ----------------
P1 = {
    "M0": "P1-M0 Setup & baseline",
    "M1": "P1-M1 Foundations (Ch.00–03, bootloader B0–B3)",
    "M2": "P1-M2 Gate G1: pin map proven (Ch.04–06a)",
    "M3": "P1-M3 Capture pipeline (Ch.06b–08)",
    "M4": "P1-M4 Gate G2: measurements (SD latency, power)",
    "M5": "P1-M5 Gate G4: stable firmware base (Ch.09–12)",
    "M6": "P1-M6 Gate G5: PCB-ready firmware (Ch.13, 15, 16, B4–B5)",
    "B": "P1-B Breadth path (all non-core labs)",
}
ms("M0", P1["M0"], "Placement check, environment, missing documents, verify [CHƯA KIỂM], buy parts.")
ms("M1", P1["M1"], "Toolchain, C for embedded, memory/cache/MPU, clocks/debug; flash over ST-Link, UART ROM and USB DFU.")
ms("M2", P1["M2"], "GPIO/EXTI/timers, OV5640 over SCCB, first DCMI frames. Opens Phase 2 gate G1.")
ms("M3", P1["M3"], "Continuous DCMI/DMA, JPEG mode, LCD over FMC, SD card + FatFs.")
ms("M4", P1["M4"], "SD write-latency histogram and current table per mode. Opens Phase 2 gate G2.")
ms("M5", P1["M5"], "Software architecture, still JPEG, MJPEG AVI, USB. Gate G4.")
ms("M6", P1["M6"], "Bootloader, reliability and testing, capstone v0.1, Phase 1 report. Gate G5.")
ms("B", P1["B"], "Every non-core lab from Phase 1 chapters. Do any time after the chapter's study ticket; not needed for gates.")

custom(1, "study", "Placement check (R14.1)",
       "10 mechanism-scenario questions across C, MCU basics and electronics, asked one at a time. "
       "Results fill the concept table in PROGRESS.md and decide where lessons start.", P1["M0"])
custom(1, "build", "Complete the environment table (R9.3)",
       "Install STM32CubeProgrammer and STM32CubeMX (ST account). Read DBGMCU_IDCODE on the board to get the "
       "silicon revision (rev Y = 400 MHz, rev V = 480 MHz; cite RM0433). Update PROGRESS.md Environment and "
       "phase1_module/MOI_TRUONG.md.", P1["M0"])
custom(1, "study", "Collect missing documents into datasheets/",
       "Priority 1–2 rows of datasheets/README.md §5: board schematic, STM32H750 errata, PM0253, AN4839/AN4838/"
       "AN4891, AN5020, UM2237, OV5640 datasheet, QSPI flash datasheet. Move each row into the tables above when saved.",
       P1["M0"])
custom(1, "build", "Verify remaining [CHƯA KIỂM] facts in Phase 1 (L3)",
       "Agent opens the PDFs and proposes a page citation for each tagged fact; learner spot-checks (R13.6). "
       "Errors go to ERRATA.md.\n\n**Pass criteria:** `grep -r 'CHƯA KIỂM' docs/phase1` returns nothing; each "
       "replaced fact has document + revision + page.", P1["M0"])
custom(1, "build", "Buy and check Phase 1 parts (BOM)",
       "Order from docs/phase1/17_bom_phase1.md (CXT first, Shopee for the rest). On arrival, check each part "
       "against the BOM (marking, package, module pinout) and photograph it into the logbook.\n\n"
       "**Pass criteria:** every BOM line marked received + checked.", P1["M0"])

ch_ms = {"00": "M1", "01": "M1", "01b": "M1", "02": "M1", "03": "M1", "04": "M2", "05": "M2", "06": "M2",
         "07": "M3", "08": "M3", "09": "M5", "10": "M5", "11": "M5", "12": "M5", "13": "M6", "14": "M4", "15": "M6"}
lab_ms_override = {"L6.4": "M3", "L6.5": "M3", "L8.3": "M4", "L8.5": "M5"}

for f in sorted((DOCS / "phase1").glob("[0-9]*.md")):
    num = f.name.split("_")[0]
    if num not in ch_ms:
        continue
    rel = f"phase1/{f.name}"
    study(1, rel, P1[ch_ms[num]])
    for lid, ltitle, body in labs(f):
        core = lid in P1_CORE
        key = lab_ms_override.get(lid, ch_ms[num]) if core else "B"
        build(1, lid, ltitle, body, f"docs/{rel}", P1[key], core)

study(1, "phase1/13a_lo_trinh_bootloader_nguoi_moi.md", P1["M1"],
      " Stages 0–3 of the beginner route (tools, videos, reading, 18 questions).")

bl = ROOT / "phase1_module/bootloader_lab/HUONG_DAN.md"
for bid, btitle, body in labs(bl, head=r"^## (B\d)\.\s*(.+)$"):
    build(1, bid, btitle, body, "phase1_module/bootloader_lab/HUONG_DAN.md",
          P1["M1"] if bid in ("B0", "B1", "B2", "B3") else P1["M6"], True, ("bootloader",))

custom(1, "build", "Capstone M1: flash three ways from an empty folder",
       "From an empty folder, own CMake project: build, then flash over ST-Link, UART ROM bootloader (own AN3155 "
       "script) and USB DFU. Explain the map file and the boot address with page citations (RM0433, AN2606).\n\n"
       "**Pass criteria:** the same binary runs after each of the 3 paths; logbook has the map-file walkthrough "
       "with citations.", P1["M1"], ("capstone",))
custom(1, "build", "Capstone M2 (gate G1): first OV5640 frame, pin map proven",
       "OV5640 configured over SCCB, one QVGA frame captured by DCMI into RAM and dumped to PC; every pin in "
       "mau/pin_map.csv confirmed by measurement.\n\n**Pass criteria:** test-pattern frame matches on PC; "
       "pin map with measured evidence per pin.", P1["M2"], ("capstone",))
custom(1, "build", "Capstone M3: live preview + raw frame to SD",
       "Continuous capture shown on the LCD; a key press saves a raw frame to the SD card through FatFs.\n\n"
       "**Pass criteria:** preview fps measured; saved file opens on PC; no DMA overrun in 10 min.",
       P1["M3"], ("capstone",))
custom(1, "build", "Capstone M4 (gate G2): current table + SD latency histogram",
       "Measured current per operating mode and SD write-latency histogram, packaged as Phase 2 input data.\n\n"
       "**Pass criteria:** CSV + plots generated by script; battery-life estimate with method stated.",
       P1["M4"], ("capstone",))
custom(1, "build", "Capstone M5 (gate G4): JPEG still + MJPEG AVI + USB MSC together",
       "One firmware does stills, video and USB mass storage without restarting.\n\n**Pass criteria:** the "
       "test table in Ch.16 §4 rows for still/video/USB pass.", P1["M5"], ("capstone",))
custom(1, "build", "Capstone Phase 1: camera firmware v0.1 (Ch.16)",
       f"Spec and the 4-level verification chain in [docs/phase1/16_capstone_phase1.md]({REPO}docs/phase1/16_capstone_phase1.md).\n\n"
       "**Pass criteria:** every row of the Level 4 hardware test table passes; ARCHITECTURE.md answers §3.",
       P1["M6"], ("capstone",))
custom(1, "build", "Phase 1 report",
       f"Write the Phase 1 report following [docs/bao_cao/]({REPO}docs/bao_cao/) (evidence, structure, "
       "script-generated numbers, export).\n\n**Pass criteria:** every number traces to a logbook file or script; "
       "PDF exported; public-repo hygiene checklist passed.", P1["M6"])

# ---------------- Phase 2 ----------------
P2 = {
    "M1": "P2-M1 Architecture & tools (Ch.00–01)",
    "M2": "P2-M2 Schematic blocks (Ch.02–06)",
    "M3": "P2-M3 Gate G3: schematic verified (Ch.07)",
    "M4": "P2-M4 Gate G4: stackup, placement, routing (Ch.08–10)",
    "M5": "P2-M5 Manufacturing & assembly (Ch.11)",
    "M6": "P2-M6 Gate G5: bring-up (Ch.12)",
    "M7": "P2-M7 Measurement, rev B, capstone (Ch.13–14)",
    "B": "P2-B Breadth path (all non-core labs)",
}
desc2 = {"M1": "KiCad workflow, block diagram, budgets, LQFP pin map. Needs Phase 1 G1/G2 data.",
         "M2": "Power, MCU core, external memory, camera/LCD, SD/USB/buttons.",
         "M3": "Calc sheets, ERC, net compare, SPICE, review checklist, BOM from VN stock.",
         "M4": "Stackup/impedance, block-first placement, routing, stitch last, DRC 0/0/0.",
         "M5": "Fabrication outputs, DFM, assembly and soldering LQFP/TSOP.",
         "M6": "First power-up step by step, SDRAM test, Phase 1 firmware on own board.",
         "M7": "Power/thermal/current measurements vs Phase 1, issue list, rev B, Phase 2 report.",
         "B": "Every non-core lab from Phase 2 chapters."}
for k, t in P2.items():
    ms(k, t, desc2[k])
custom(2, "build", "Decide the PCB MCU (H723ZG vs H750ZB) and update docs/phase2",
       "Compare using Phase 1 measurements (flash size, pins, peripherals, price/stock in VN). Record the decision "
       "as an ADR; update docs/phase2 (still H723) and close ERRATA entry 2026-12-06.\n\n**Pass criteria:** ADR "
       "with sources; docs/phase2 consistent with the chosen chip.", P2["M1"])
ch2 = {"00": "M1", "01": "M1", "02": "M2", "03": "M2", "04": "M2", "05": "M2", "06": "M2", "07": "M3",
       "08": "M4", "09": "M4", "10": "M4", "11": "M5", "12": "M6", "13": "M7"}
for f in sorted((DOCS / "phase2").glob("[0-9]*.md")):
    num = f.name.split("_")[0]
    if num not in ch2:
        continue
    rel = f"phase2/{f.name}"
    study(2, rel, P2[ch2[num]])
    for lid, ltitle, body in labs(f):
        core = is_core_by_heading(ltitle)
        build(2, lid, ltitle, body, f"docs/{rel}", P2[ch2[num]] if core else P2["B"], core)
custom(2, "build", "Capstone Phase 2: board rev A (Ch.14)",
       f"Spec and 4-level verification in [docs/phase2/14_capstone_phase2.md]({REPO}docs/phase2/14_capstone_phase2.md).\n\n"
       "**Pass criteria:** all 4 levels (calc, ERC/review, simulation, board measurement) have evidence.",
       P2["M7"], ("capstone",))
custom(2, "build", "Phase 2 report", "Write the Phase 2 report per docs/bao_cao/.", P2["M7"])

# ---------------- Phase 3 ----------------
P3 = {
    "M1": "P3-M1 Imaging foundations & ISP (Ch.00–01)",
    "M2": "P3-M2 3A: AE, AWB, AF (Ch.02–04)",
    "M3": "P3-M3 Filters & M7 optimization (Ch.05–06)",
    "M4": "P3-M4 Embedded ML: scene & face (Ch.07–09)",
    "M5": "P3-M5 Capstone v0.3 & report (Ch.10)",
    "B": "P3-B Breadth path (all non-core labs)",
}
desc3 = {"M1": "PC-reference-first workflow, test images, quality metrics, own ISP from RAW.",
         "M2": "Metering, exposure loop, flicker, AWB algorithms, focus metrics and search, VCM.",
         "M3": "Point ops, CLAHE, convolution, denoise, HDR; tiling, fixed-point, SIMD, CMSIS-DSP, DMA2D, JPEG codec.",
         "M4": "Data, training, quantization, deployment; scene classification; face detection for AE/AF.",
         "M5": "Smart Auto mode + filters with the algorithm verification chain; Phase 3 report.",
         "B": "Every non-core lab from Phase 3 chapters."}
for k, t in P3.items():
    ms(k, t, desc3[k])
ch3 = {"00": "M1", "01": "M1", "02": "M2", "03": "M2", "04": "M2", "05": "M3", "06": "M3", "07": "M4", "08": "M4",
       "09": "M4"}
P3_CORE = set()
for ln in (DOCS / "phase3/README.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"^\| (\d+) \| .*\| (L[^|]+) \|$", ln)
    if m:
        P3_CORE |= expand(m.group(2))
for f in sorted((DOCS / "phase3").glob("[0-9]*.md")):
    num = f.name.split("_")[0]
    if num not in ch3:
        continue
    rel = f"phase3/{f.name}"
    study(3, rel, P3[ch3[num]])
    for lid, ltitle, body in labs(f):
        core = lid in P3_CORE
        build(3, lid, ltitle, body, f"docs/{rel}", P3[ch3[num]] if core else P3["B"], core)
custom(3, "build", "Capstone Phase 3: firmware v0.3 smart Auto (Ch.10)",
       f"Spec and verification in [docs/phase3/10_capstone_phase3.md]({REPO}docs/phase3/10_capstone_phase3.md).\n\n"
       "**Pass criteria:** real-scene test table passes; PC reference vs MCU results within stated tolerance.",
       P3["M5"], ("capstone",))
custom(3, "build", "Phase 3 report", "Write the Phase 3 report per docs/bao_cao/.", P3["M5"])

# ---------------- Phase 4 ----------------
P4 = {
    "M1": "P4-M1 Why N6 & platform (Ch.00–01)",
    "M2": "P4-M2 Port firmware to N6 (Ch.02)",
    "M3": "P4-M3 MIPI CSI-2, ISP, H.264/MP4 (Ch.03–04)",
    "M4": "P4-M4 NPU & TrustZone secure boot (Ch.05–06)",
    "M5": "P4-M5 N6 PCB (Ch.07)",
    "M6": "P4-M6 Capstone v2 & final report (Ch.08)",
    "B": "P4-B Breadth path (all non-core labs)",
}
desc4 = {"M1": "H7 vs N6 by Phase 1–3 measurements, dev kit, Cortex-M55/Helium, memory map, boot.",
         "M2": "Hardware abstraction layer; what is kept, what is rewritten.",
         "M3": "CSI-2, new sensor, hardware ISP and 3A vs Phase 3; hardware H.264, power-loss-safe MP4.",
         "M4": "Phase 3 models on the NPU; TrustZone-M and ST secure boot chain.",
         "M5": "SoM vs chip-down, BGA, 6 layers, multi-rail power, MIPI routing, PCBA.",
         "M6": "Camera v2 + H7 vs N6 comparison table; final project report.",
         "B": "Every non-core lab from Phase 4 chapters."}
for k, t in P4.items():
    ms(k, t, desc4[k])
ch4 = {"00": "M1", "01": "M1", "02": "M2", "03": "M3", "04": "M3", "05": "M4", "06": "M4", "07": "M5"}
for f in sorted((DOCS / "phase4").glob("[0-9]*.md")):
    num = f.name.split("_")[0]
    if num not in ch4:
        continue
    rel = f"phase4/{f.name}"
    study(4, rel, P4[ch4[num]])
    for lid, ltitle, body in labs(f):
        core = is_core_by_heading(ltitle)
        build(4, lid, ltitle, body, f"docs/{rel}", P4[ch4[num]] if core else P4["B"], core)
custom(4, "build", "Capstone Phase 4: camera v2 on STM32N6 (Ch.08)",
       f"Spec in [docs/phase4/08_capstone_phase4.md]({REPO}docs/phase4/08_capstone_phase4.md).\n\n"
       "**Pass criteria:** verification chain passes; H7 vs N6 comparison table filled from measurements.",
       P4["M6"], ("capstone",))
custom(4, "build", "Final project report", "Write the Phase 4 / whole-project report per docs/bao_cao/.", P4["M6"])

# ---------------- outputs ----------------
labels = [
    ("phase:1-modules", "1d76db"), ("phase:2-pcb", "5319e7"), ("phase:3-imaging", "0e8a16"), ("phase:4-n6", "b60205"),
    ("type:study", "c5def5"), ("type:build", "fbca04"), ("path:core", "000000"), ("path:breadth", "bfdadc"),
    ("capstone", "d93f0b"), ("bootloader", "006b75"),
]
(ROOT / "tools/plan.json").write_text(json.dumps(
    {"labels": labels, "milestones": milestones, "issues": issues}, ensure_ascii=False, indent=1), encoding="utf-8")

# counts
from collections import Counter
c = Counter(i["milestone"] for i in issues)
for m in milestones:
    print(f"{c[m['title']]:4d}  {m['title']}")
print(len(milestones), "milestones,", len(issues), "issues,",
      sum('type:study' in i['labels'] for i in issues), "study,",
      sum('path:core' in i['labels'] for i in issues), "core labs")
