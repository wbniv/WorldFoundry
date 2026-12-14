# Clock settings include dependency audit

Checked 2026-12-14 against all 19 Clocks settings schemas after adding `clocktime.inc` to Minute Machine and Tourbillon.

| Schemas | Direct `.inc` references | References present in cached dependency trace | Missing |
|---|---:|---:|---:|
| All 19 clock settings schemas | 73 | 73 | 0 |

Each schema cache entry records the `.oas` source, generated `.ht` header and the include files opened by `prep` through `WF_PREP_DEPFILE`. The cache identity fingerprints the recorded files, so an edit to any recorded include invalidates its dependent schema. Both new `clocktime.inc` references appear in the Minute Machine and Tourbillon traces. The other 17 schemas' direct includes are likewise present. No build dependency change is needed.

The audit compared each `@include *.inc` in `wfsource/source/oas/*settings.oas` for the 19 IDs in `wflevels/clocks-menu.manifest` with `build-docker/schema-cache/<schema>.json` after `scripts/clocks-levels.sh update` regenerated the cache.
