# Recording notes for lesson 5.1

- CI runs: GitHub-hosted `ubuntu-latest` runners. While the repository is private these are 2 vCPU, 8 GB machines;
  the CPU model is printed by the `Runner` step of every job.
- Rehearsal runs are dispatched on the branches `rehearsal/l5-1-broken` and `rehearsal/l5-1-fixed`, which point at the
  tags `l5-1-broken` and `l5-1-fixed`. Actions caches are scoped per branch, so the two states never share a cache.
- Before each cycle the branch caches are deleted, so every cycle starts with a cold key.
- Screen capture, editing and narration happen on a separate machine from the CI runners.
