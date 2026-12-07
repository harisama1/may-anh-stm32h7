#!/usr/bin/env python3
"""Create labels, milestones and issues on GitHub from tools/plan.json.

Idempotent: existing labels/milestones/issues (matched by title) are skipped, so the script can be re-run
after a failure. Throttled to stay under GitHub's content-creation limits.
Writes tools/plan_numbers.json: issue title -> number, milestone title -> number.
"""
import json, subprocess, time, pathlib, sys

REPO = "harisama1/may-anh-stm32h7"
ROOT = pathlib.Path(__file__).resolve().parent.parent
plan = json.loads((ROOT / "tools/plan.json").read_text(encoding="utf-8"))


def gh(args, data=None, retries=5):
    for attempt in range(retries):
        p = subprocess.run(["gh", "api", *args, "--input", "-"] if data is not None else ["gh", "api", *args],
                           input=json.dumps(data) if data is not None else None,
                           capture_output=True, text=True)
        if p.returncode == 0:
            return json.loads(p.stdout) if p.stdout.strip() else None
        err = p.stderr + p.stdout
        if "rate limit" in err.lower() or "abuse" in err.lower() or "502" in err or "503" in err:
            wait = 60 * (attempt + 1)
            print(f"  rate limited, sleeping {wait}s", flush=True)
            time.sleep(wait)
            continue
        raise RuntimeError(err)
    raise RuntimeError("too many retries")


def paged(path):
    out, page = [], 1
    while True:
        chunk = gh([f"{path}{'&' if '?' in path else '?'}per_page=100&page={page}"])
        out += chunk
        if len(chunk) < 100:
            return out
        page += 1


# labels
have = {l["name"] for l in paged(f"repos/{REPO}/labels")}
for name, color in plan["labels"]:
    if name not in have:
        gh([f"repos/{REPO}/labels", "-X", "POST"], {"name": name, "color": color})
        print("label", name, flush=True)
        time.sleep(1)

# milestones
ms = {m["title"]: m["number"] for m in paged(f"repos/{REPO}/milestones?state=all")}
for m in plan["milestones"]:
    if m["title"] not in ms:
        r = gh([f"repos/{REPO}/milestones", "-X", "POST"], {"title": m["title"], "description": m["description"]})
        ms[m["title"]] = r["number"]
        print("milestone", r["number"], m["title"], flush=True)
        time.sleep(1.5)

# issues (in plan order, so numbers follow the plan)
existing = {i["title"]: i["number"] for i in paged(f"repos/{REPO}/issues?state=all") if "pull_request" not in i}
numbers = dict(existing)
for n, it in enumerate(plan["issues"], 1):
    if it["title"] in existing:
        continue
    r = gh([f"repos/{REPO}/issues", "-X", "POST"],
           {"title": it["title"], "body": it["body"], "labels": it["labels"], "milestone": ms[it["milestone"]]})
    numbers[it["title"]] = r["number"]
    print(f"[{n}/{len(plan['issues'])}] #{r['number']} {it['title']}", flush=True)
    (ROOT / "tools/plan_numbers.json").write_text(
        json.dumps({"issues": numbers, "milestones": ms}, ensure_ascii=False, indent=1), encoding="utf-8")
    time.sleep(2.5)

(ROOT / "tools/plan_numbers.json").write_text(
    json.dumps({"issues": numbers, "milestones": ms}, ensure_ascii=False, indent=1), encoding="utf-8")
print("done:", len(numbers), "issues,", len(ms), "milestones")
