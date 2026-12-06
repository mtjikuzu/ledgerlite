"""Group the reuse (consumer) runs by who saved the cache, from the archived evidence/runs.tsv.

Reads only files in the repository, so it works after the Actions logs have expired.
With --times, prints each group's sorted times instead.
Prints one line per group: number of runs, tasks from cache, and the spread of the build-backend Gradle time.
"""
import csv
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

runs = list(csv.DictReader(open(Path(__file__).parent / "evidence" / "runs.tsv"), delimiter="\t"))
rehearsal = [r for r in runs if not r["label"].startswith("take-")]
groups = defaultdict(list)
cold_saver = {}
for r in rehearsal:
    kind, _, n = r["label"].partition("-")
    branch = "broken" if r["branch"].endswith("broken") else "fixed"
    if kind == "cold":
        cold_saver[(branch, n)] = r["saved_by"]
    else:
        groups[(branch, cold_saver[(branch, n)], r["from_cache"])].append(int(r["gradle_s"]))


def fmt(v):
    return f"{v:g}"


if "--times" in sys.argv:
    for (branch, saver, fc), t in sorted(groups.items(), key=lambda kv: (kv[0][0] != "broken", kv[0][2])):
        print(f"{branch:<7}{fc.replace('/', ' of '):>9}  " + " ".join(str(x) for x in sorted(t)))
    sys.exit(0)

print(f"{'branch':<8}{'saved by':<15}{'runs':>4}{'from cache':>12}{'min':>7}{'median':>8}{'max':>6}   (gradle seconds)")
for (branch, saver, fc), t in sorted(groups.items(), key=lambda kv: (kv[0][0] != "broken", kv[0][2])):
    fc = fc.replace("/", " of ")
    print(f"{branch:<8}{saver:<15}{len(t):>4}{fc:>12}{fmt(min(t)):>7}{fmt(st.median(t)):>8}{fmt(max(t)):>6}")
