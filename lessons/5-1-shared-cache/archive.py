"""Archive the evidence behind the lesson 5.1 tables, so it outlives the Actions log retention period.

Usage: archive.py OUTDIR LABEL_FILE [LABEL_FILE ...]
Each label file has "run_id label" lines. For every run it writes OUTDIR/<run_id>/ with
summary.json, cache-lines.txt and compile-tasks.txt, plus OUTDIR/logs/<run_id>.log.gz,
and it rebuilds OUTDIR/runs.tsv. Uses only the gh CLI against the repository's own runs.
"""
import gzip
import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

REPO = "mtjikuzu/ledgerlite"
TASK = re.compile(r"> Task (:(?:libs|apps):[\w-]+):compileKotlin( [A-Z-]+)?\s*$")
CACHE = re.compile(r"Cache saved|Failed to save|Unable to reserve|Cache not found|Cache restored|Cache hit|Failed to restore")
GRADLE = re.compile(r"BUILD SUCCESSFUL in (?:(\d+)m )?(?:(\d+)s)?")
STAMP = re.compile(r"^\ufeff?(\d{4}-\d\d-\d\dT[\d:.]+Z) (.*)$")


def gh(*args):
    return subprocess.run(["gh", *args, "-R", REPO] if args[0] != "api" else ["gh", *args],
                          check=True, capture_output=True, text=True).stdout


def secs(a, b):
    f = lambda s: datetime.fromisoformat(s.replace("Z", "+00:00"))
    return int((f(b) - f(a)).total_seconds())


def archive(out, run_id, label):
    d = out / run_id
    d.mkdir(parents=True, exist_ok=True)
    run = json.loads(gh("api", f"repos/{REPO}/actions/runs/{run_id}"))
    jobs = json.loads(gh("api", f"repos/{REPO}/actions/runs/{run_id}/jobs"))["jobs"]
    log = gh("run", "view", run_id, "--log")
    (out / "logs").mkdir(exist_ok=True)
    with gzip.open(out / "logs" / f"{run_id}.log.gz", "wt") as fh:
        fh.write(log)
    per = {}
    for line in log.splitlines():
        job, step, rest = (line.split("\t", 2) + ["", ""])[:3]
        per.setdefault(job, []).append((step, rest))
    cache_lines, saved_by, refused, restore = [], "-", [], {}
    for job, lines in per.items():
        for step, rest in lines:
            m = STAMP.match(rest)
            text = m.group(2) if m else rest
            if CACHE.search(text):
                cache_lines.append(f"{job}\t{step}\t{m.group(1) if m else ''}\t{text}")
                if "Cache saved with key" in text:
                    saved_by = job
                if "Unable to reserve cache" in text:
                    refused.append(job)
                if "Cache not found" in text:
                    restore[job] = "not found"
                if "Cache restored from key" in text or "Cache hit" in text:
                    restore[job] = "restored"
    (d / "cache-lines.txt").write_text("\n".join(cache_lines) + "\n")
    bb = [rest for _, rest in per.get("build-backend", [])]
    tasks, gt = [], []
    for rest in bb:
        m = STAMP.match(rest)
        text = m.group(2) if m else rest
        t = TASK.search(text)
        if t:
            tasks.append((t.group(1), (t.group(2) or "").strip() or "compiled"))
        g = GRADLE.search(text)
        if g:
            gt.append(int(g.group(1) or 0) * 60 + int(g.group(2) or 0))
    (d / "compile-tasks.txt").write_text("".join(f"{n}\t{s}\n" for n, s in tasks))
    cpu = [re.sub(r"^.*Z ", "", rest) for _, rest in per.get("build-backend", []) if "cpu=" in rest and "echo" not in rest]
    summary = {
        "run_id": run_id, "label": label, "branch": run["head_branch"], "sha": run["head_sha"][:7],
        "event": run["event"], "conclusion": run["conclusion"], "created_at": run["created_at"],
        "saved_by": saved_by, "refused": sorted(refused), "restore_at_start": restore,
        "build_backend_compile_tasks": len(tasks),
        "build_backend_from_cache": sum(1 for _, s in tasks if s == "FROM-CACHE"),
        "build_backend_gradle_s": gt[-1] if gt else None,
        "runner_cpus": cpu[0] if cpu else None,
        "jobs": {j["name"]: {"started_at": j["started_at"], "completed_at": j["completed_at"],
                             "job_s": secs(j["started_at"], j["completed_at"]), "conclusion": j["conclusion"]}
                 for j in jobs},
    }
    (d / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    return summary


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for lf in sys.argv[2:]:
        for line in open(lf):
            if line.strip() and not line.startswith("#"):
                run_id, label = line.split(None, 1)
                rows.append(archive(out, run_id, label.strip()))
                print(run_id, label.strip(), file=sys.stderr)
    cols = ["run_id", "label", "branch", "sha", "conclusion", "saved_by", "refused", "from_cache", "gradle_s", "job_s",
            "first_finished", "last_finished"]
    with open(out / "runs.tsv", "w") as fh:
        fh.write("\t".join(cols) + "\n")
        for s in rows:
            j = s["jobs"]
            order = sorted(j, key=lambda k: j[k]["completed_at"])
            fh.write("\t".join(map(str, [
                s["run_id"], s["label"], s["branch"], s["sha"], s["conclusion"], s["saved_by"], len(s["refused"]),
                f'{s["build_backend_from_cache"]}/{s["build_backend_compile_tasks"]}', s["build_backend_gradle_s"],
                j["build-backend"]["job_s"], order[0], order[-1]])) + "\n")


if __name__ == "__main__":
    main()
