#!/usr/bin/env python3
"""Render PLAN.md from the live GitHub state (open milestones and their open issues).

GitHub Issues are the source of truth. Run: python3 tools/render_plan.py
"""
import json, pathlib, subprocess

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = "harisama1/may-anh-stm32h7"
GH = f"https://github.com/{REPO}"


def gh_json(*args):
    out = subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout
    return json.loads(out)


milestones = gh_json("api", f"repos/{REPO}/milestones?state=open&per_page=100")
issues = gh_json("issue", "list", "-R", REPO, "--state", "open", "--limit", "500",
                 "--json", "number,title,milestone,labels")

ORDER = ["P1-M0", "P1-S1", "P1-S2", "P1-S3", "P1-S4", "P1-S5", "P1-M2", "P1-M3", "P1-M4", "P1-M5", "P1-M6", "P2", "P3", "P4"]


def rank(title):
    for i, p in enumerate(ORDER):
        if title.startswith(p):
            return i
    return len(ORDER)


milestones.sort(key=lambda m: rank(m["title"]))
out = ["# Plan — milestones and open tasks", "",
       "Generated from GitHub by `python3 tools/render_plan.py`. **GitHub Issues are the source of truth.**", "",
       "Condensed on 2026-12-11 (RULES v1.5, R14.9–R14.10): only the near milestones have detailed tickets.",
       "Later milestones keep their gate/capstone ticket; their lab tickets and reading units are created",
       "just-in-time from the chapter guides when the milestone starts. Phases 2–4 are placeholders.", "",
       f"Open: {len(milestones)} milestones, {len(issues)} issues.", ""]
for m in milestones:
    out += [f"## [{m['title']}]({GH}/milestone/{m['number']})", "", m.get("description") or "", ""]
    mine = sorted((i for i in issues if i["milestone"] and i["milestone"]["number"] == m["number"]),
                  key=lambda i: i["number"])
    if not mine:
        out += ["_No open tickets yet (created when the milestone starts)._", ""]
        continue
    out += ["| # | Type | Task |", "|---|---|---|"]
    for i in mine:
        kind = i["title"].split("]")[0][1:] if i["title"].startswith("[") else "-"
        title = i["title"].split("] ", 1)[-1]
        tag = " (capstone)" if any(l["name"] == "capstone" for l in i["labels"]) else ""
        out.append(f"| [#{i['number']}]({GH}/issues/{i['number']}) | {kind} | {title}{tag} |")
    out.append("")
(ROOT / "PLAN.md").write_text("\n".join(out), encoding="utf-8")
print("PLAN.md written:", len(milestones), "milestones,", len(issues), "issues")
