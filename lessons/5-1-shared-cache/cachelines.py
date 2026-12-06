"""Print cache lines from an archived Actions log, one per line, as "time job: message" (UTC).

Usage: cachelines.sh RUN_ID [REGEX]
Reads evidence/logs/RUN_ID.log.gz, the full log saved by archive.py, so it works after the
Actions retention period. The message text is printed exactly as the log has it.
"""
import gzip
import re
import sys
from pathlib import Path

run = sys.argv[1]
pattern = re.compile(sys.argv[2] if len(sys.argv) > 2 else r"Cache saved|Failed to save|Cache not found|Cache restored")
stamp = re.compile(r"^\ufeff?\d{4}-\d\d-\d\dT([\d:]+)[\d.]*Z (.*)$")
with gzip.open(Path(__file__).parent / "evidence" / "logs" / f"{run}.log.gz", "rt") as fh:
    for line in fh:
        job, _, rest = line.rstrip("\n").partition("\t")
        _, _, msg = rest.partition("\t")
        m = stamp.match(msg)
        text = m.group(2) if m else msg
        clock = (m.group(1) + " UTC") if m else ""
        if pattern.search(text):
            print(f"{clock} {job}: {text}")
