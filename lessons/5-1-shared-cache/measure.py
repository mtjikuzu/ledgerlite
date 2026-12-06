"""Build the lesson 5.1 table from real workflow runs (see measure.sh)."""
import json
import re
import subprocess
import sys
from datetime import datetime

TASK = re.compile(r"> Task (:(?:libs|apps):[\w-]+):compileKotlin( [A-Z-]+)?\s*$")
GRADLE_TIME = re.compile(r"BUILD SUCCESSFUL in (?:(\d+)m )?(?:(\d+)s)?")


def gh(*args: str) -> str:
    return subprocess.run(["gh", *args], check=True, capture_output=True, text=True).stdout


def seconds(start: str, end: str) -> int:
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return int((f(end) - f(start)).total_seconds())


def measure(run_id: str) -> dict:
    jobs = json.loads(gh("run", "view", run_id, "--json", "jobs"))["jobs"]
    log = gh("run", "view", run_id, "--log")
    per_job = {}
    for line in log.splitlines():
        job, _, rest = line.partition("\t")
        per_job.setdefault(job, []).append(rest)
    row = {"run": run_id, "saved_by": "-", "refused": []}
    for job, lines in per_job.items():
        text = "\n".join(lines)
        if "Cache saved with key" in text:
            row["saved_by"] = job
        if "Unable to reserve cache" in text:
            row["refused"].append(job)
    bb = per_job.get("build-backend", [])
    tasks = [m for m in (TASK.search(l) for l in bb) if m]
    row["compile_total"] = len(tasks)
    row["from_cache"] = sum(1 for m in tasks if (m.group(2) or "").strip() == "FROM-CACHE")
    gt = [GRADLE_TIME.search(l) for l in bb]
    gt = [m for m in gt if m]
    row["gradle_s"] = int(gt[-1].group(1) or 0) * 60 + int(gt[-1].group(2) or 0) if gt else None
    for j in jobs:
        if j["name"] == "build-backend":
            row["job_s"] = seconds(j["startedAt"], j["completedAt"])
    return row


def main() -> None:
    pairs = [l.split(None, 1) for l in open(sys.argv[1]) if l.strip() and not l.startswith("#")]
    print(f"{'run':>12}  {'kind':<11} {'cache saved by':<14} {'refused':>7}  {'build-backend from cache':>24} {'gradle':>7} {'job':>6}")
    for run_id, label in pairs:
        r = measure(run_id)
        fc = f"{r['from_cache']} of {r['compile_total']}"
        g = f"{r['gradle_s']}s" if r["gradle_s"] is not None else "-"
        print(f"{r['run']:>12}  {label.strip():<11} {r['saved_by']:<14} {len(r['refused']):>7}  {fc:>24} {g:>7} {r.get('job_s', 0):>5}s")


if __name__ == "__main__":
    main()
