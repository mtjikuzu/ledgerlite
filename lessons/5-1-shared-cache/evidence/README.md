# Evidence archive for lesson 5.1

GitHub Actions logs expire after the retention period. This folder keeps what the lesson's tables and claims rest on.

Contents, for every run in `results/runs-broken.txt` and `results/runs-fixed.txt` (40 rehearsal runs) and the four runs recorded on camera (`take-cold`, `take-consumer` on each branch):

- `runs.tsv`: one row per run: branch, commit, who saved the cache, refusals, build-backend tasks from cache, Gradle seconds, job seconds, first and last job to finish.
- `<run id>/summary.json`: the same facts per job, with start and finish times, runner CPUs, and whether each job's restore step found a cache.
- `<run id>/cache-lines.txt`: every cache line from the logs (restore, not found, saved, refused) with job, step and UTC time.
- `<run id>/compile-tasks.txt`: the build-backend compileKotlin tasks and whether each one came from cache.
- `logs/<run id>.log.gz`: the full job logs.

Rebuild with `archive.py evidence results/runs-broken.txt results/runs-fixed.txt TAKE_FILE...` (needs `gh` and runs that have not expired). `groups.sh` (reuse runs grouped by who saved the cache; `--times` lists each group's sorted times) reads `runs.tsv` only, and `cachelines.sh RUN_ID [REGEX]` prints cache lines from an archived log.

What the archive shows:

- In all 22 cold runs, all three jobs logged `Cache not found for input keys`: nothing was restored, from the branch or from main. Main has never run this workflow and holds no cache.
- The job that saved was the first job to reach its save step, in all 10 broken rehearsal cycles and in the broken take.
- The runs named `consumer-N` restore the cache that the preceding `cold-N` run saved on the same branch and commit.
