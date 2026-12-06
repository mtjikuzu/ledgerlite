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
