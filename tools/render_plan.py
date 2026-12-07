#!/usr/bin/env python3
"""Render PLAN.md from tools/plan.json + tools/plan_numbers.json (issue/milestone numbers on GitHub)."""
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
plan = json.loads((ROOT / "tools/plan.json").read_text(encoding="utf-8"))
nums = json.loads((ROOT / "tools/plan_numbers.json").read_text(encoding="utf-8"))
GH = "https://github.com/harisama1/may-anh-stm32h7"

out = ["# Plan — phases → milestones → tasks", "",
       "Created on GitHub on 2026-12-07 from the chapter files by `tools/gen_plan.py` + `tools/create_issues.py`",
       "(RULES.md R8). **GitHub Issues are the source of truth**; this file is a generated index",
       "(`python3 tools/render_plan.py`).", "",
       "- One **study** ticket per chapter, one **build** ticket per lab, plus setup, capstone and report tickets.",
       "- `path:core` labs open the gates; `path:breadth` labs sit in each phase's Breadth milestone and can be done",
       "  any time after the chapter's study ticket.",
       "- Phase order: Phase 2 starts once Phase 1 reaches G1/G2 data (see docs/phase2/README.md).", ""]

counts = {}
for it in plan["issues"]:
    counts[it["milestone"]] = counts.get(it["milestone"], 0) + 1

phase = None
for m in plan["milestones"]:
    ph = m["title"].split("-")[0]
    if ph != phase:
        phase = ph
        out += [f"## Phase {ph[1:]}", ""]
    mnum = nums["milestones"].get(m["title"])
    link = f"[{m['title']}]({GH}/milestone/{mnum})" if mnum else m["title"]
    out += [f"### {link}", "", m["description"], "", "| # | Type | Task |", "|---|---|---|"]
    for it in plan["issues"]:
        if it["milestone"] != m["title"]:
            continue
        n = nums["issues"].get(it["title"])
        kind = it["title"].split("]")[0][1:]
        title = it["title"].split("] ", 1)[1]
        ref = f"[#{n}]({GH}/issues/{n})" if n else "—"
        tag = " (capstone)" if "capstone" in it["labels"] else ""
        out.append(f"| {ref} | {kind} | {title}{tag} |")
    out.append("")

total = len(plan["issues"])
out.insert(9, f"Totals: {len(plan['milestones'])} milestones, {total} issues.\n")
(ROOT / "PLAN.md").write_text("\n".join(out), encoding="utf-8")
print("PLAN.md written,", total, "issues")
