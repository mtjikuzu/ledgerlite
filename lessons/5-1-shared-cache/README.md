# Lesson 5.1: three CI jobs, one Gradle cache

Status: rehearsal. Results and chapter times are added after the measured runs.

## The setup on `l5-1-broken`

`.github/workflows/ci.yml` has three parallel jobs: `build-backend`, `test-core` and `test-data`. All three use
`actions/cache` with the same key on `~/.gradle/caches` and `~/.gradle/wrapper`, and all three try to save it.

A GitHub Actions cache entry is immutable. The first job to reserve the key writes it, the other jobs log
`Unable to reserve cache with key ...` and their entries are discarded. Every later run with the same key restores
that first entry and does not save again.

## The fix on `l5-1-fixed`

Only `build-backend` saves the cache. The two test jobs use `actions/cache/restore`, which restores and never saves.

## Measure

```
lessons/5-1-shared-cache/measure.sh lessons/5-1-shared-cache/results/runs-broken.txt
lessons/5-1-shared-cache/measure.sh lessons/5-1-shared-cache/results/runs-fixed.txt
```

A cycle is: delete the branch caches, run the workflow once (cold, the jobs race to write), run it again (consumer,
exact key hit). The table counts how many `compileKotlin` tasks in `build-backend` came FROM-CACHE.

## Rehearsal results (6 Dec 2026, private repo, ubuntu-latest 2 vCPU runners)

Ten cycles per state. Run IDs are in `results/runs-broken.txt` and `results/runs-fixed.txt`; the tables are the
unedited output of `measure.sh` and `compare.sh` in `results/before.txt`, `results/after.txt` and `results/compare.txt`.

- Broken: in every cold run exactly one job saved the cache and two were refused. The winner was test-core 5 times,
  test-data 4 times and build-backend once. The next build-backend got 4, 8 or 13 of 13 compileKotlin tasks from cache,
  matching the modules the winner had compiled. Median Gradle time of the consumer build-backend: 68 s.
- Fixed: build-backend saved the cache in all 10 cold runs and every consumer build-backend got 13 of 13 from cache.
  Median Gradle time: 21.5 s.
- Gradle time is the `BUILD SUCCESSFUL in` line of the Build step. Job time includes checkout, Java setup and cache restore.
