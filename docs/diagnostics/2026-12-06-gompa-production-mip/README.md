# Gompa mipmapping device evidence

The evidence directories contain coordinator receipts, frame samples, memory
snapshots and captures for the runs described in the [production plan](../../plans/2026-12-06-production-mipmapping.md).
Large raw text logs are stored losslessly as `.gz` files; for example, use
`gzip -dc packed-evidence/on/run-1/wf.log.gz` to read one. Smaller evidence
files retain their original names and contents.
