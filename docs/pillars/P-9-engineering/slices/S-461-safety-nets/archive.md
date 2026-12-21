# Archive — S-461 Safety nets

## What landed

| Tasks | What landed | Commits |
|---|---|---|

## Decisions

1. **Phase 1 is step 461.** Expected merges: 7, one per working task; at 14 the phase stops and reports.
2. **`server` is mapped too.** The plan names four folders; the server imports all of them, and its checks move into `app` in phase 7.
3. **`core` is a tenth part in the map.** The plan lets only `exporters.eq` import it, so the
   binary readers and writers need a name the checker can hold them to. `app`'s "all of the
   above" doesn't include it.
4. **Not all of `core/` is in `core`.** `core.env` and `core.paths` are `app` (settings, and
   keeping writes in the output folder). `core.eqg` is `exporters.gltf` while most of it is the
   GLB and sidecar writers; phase 3 takes those out, and what stays goes to `exporters.eq`.
5. **Splitting a module needs `--record-new`.** A recorded break is a pair of module names, so
   code moved to a new module brings its old breaks back as new ones. The commit that moves it
   records them and drops the old lines; one old break may become several.

## Follow-ups

## Notes
