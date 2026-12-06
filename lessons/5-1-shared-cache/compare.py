"""Before and after table for lesson 5.1 from two runs files (consumer runs only).

Usage: python3 compare.py BROKEN_RUNS FIXED_RUNS
"""
import statistics
import sys

from measure import measure


def consumers(path):
    rows = []
    for line in open(path):
        if line.strip() and not line.startswith("#"):
            run_id, label = line.split(None, 1)
            if label.startswith("consumer"):
                rows.append(measure(run_id))
    return rows


def main():
    before, after = consumers(sys.argv[1]), consumers(sys.argv[2])
    print(f"{'cycle':>5}   {'before: from cache':>18} {'gradle':>7}   {'after: from cache':>17} {'gradle':>7}")
    for i in range(max(len(before), len(after))):
        b = before[i] if i < len(before) else None
        a = after[i] if i < len(after) else None
        fb = f"{b['from_cache']} of {b['compile_total']}" if b else "-"
        fa = f"{a['from_cache']} of {a['compile_total']}" if a else "-"
        gb = f"{b['gradle_s']}s" if b else "-"
        ga = f"{a['gradle_s']}s" if a else "-"
        print(f"{i + 1:>5}   {fb:>18} {gb:>7}   {fa:>17} {ga:>7}")
    mb = statistics.median(r["gradle_s"] for r in before)
    ma = statistics.median(r["gradle_s"] for r in after)
    print(f"{'median':>5}   {'':>18} {mb:>6g}s   {'':>17} {ma:>6g}s")


if __name__ == "__main__":
    main()
