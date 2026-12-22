# Coordinator storage failure during the Cast1 profiles

On 22 December 2026 the service stayed up while the queue became unreachable. All times here are Bangkok time. The host journal establishes the order of events. It does not establish database corruption or explain the later open failure.

| Time | Observation |
|---|---|
| 21:44:23 | A worker start and a scheduler operation failed with SQLite code 13, `SQLITE_FULL`. |
| 21:45:00 | The file cleanup task deferred work after a disk I/O error. |
| 21:45:38 | The scheduler reported code 14, `SQLITE_CANTOPEN`, when opening a connection. |
| 21:52 | This session reclaimed 7.46 GiB of old temporary packages and exports plus 3.21 GiB of generated build outputs. The filesystem reported 43 GiB free. |
| 21:58 | The host reported 104 GiB free after additional cleanup. The coordinator socket still returned `EAGAIN` to the queue client. |

The last successful queue snapshot included the requested profiles. A lost watcher cannot establish whether a job ran. Check the original IDs and any outstanding cleanup obligations before resubmitting work. A successful connection alone is insufficient evidence of restored scheduling.

## Changes worth testing in the coordinator

A source review of the separate coordinator checkout at `b78affb7` found a 16 MiB free-space allowance at APK staging in `scripts/wf_device/service.py`. Several producers also check their own space. An upload can pass those checks and later compete with recordings, profiles and unrelated builds for the space needed to finish a job.

1. **Protect the job ledger.** Budget simultaneous uploads, captures and evidence on each actual filesystem. Check available bytes and inodes before admitting work and again before large writes. Keep a reserve for SQLite transactions, the write-ahead log, cancellation and cleanup receipts. Separate the ledger from bulk artifacts where deployment permits. Exercise outside writers that consume space after admission.
2. **Keep status available.** On a storage fault, stop granting new device sessions. Keep a small health response independent of normal database queries. Include the last successful write, the failing operation and error code, the age of the last queue snapshot and when the service will retry. Rate-limit identical errors. A stale snapshot must never grant ownership.
3. **Recover safely.** Roll back failed writes and close failed connections and descriptors. Retry with backoff. Distinguish a full filesystem from access, missing path, I/O or open-file-limit failures. Check a fresh connection and a committed probe after space returns. If I/O errors persist or integrity is doubtful, keep dispatch paused for operator review. Preserve the database and its WAL.
4. **Reconcile in-flight work.** Consult the job record, worker and device journals before restarting work. Preserve reservations, owner identity and cleanup obligations. If an install or input may already have run, require evidence or recovery before any replay. An ambiguous result must not become a success or an automatic retry.

## Acceptance test

Use a small disposable filesystem and simulated workers. Fill it during staging, grant, evidence capture and completion separately. Inject an open failure after a full-disk error. Hold the fault through multiple retry periods, free space, and repeat across a service restart. Check bounded logging and descriptor use, a responsive health check, intact previously committed evidence, one owner per device, and one terminal result per job. Confirm new dispatch resumes only after durable writes and reconciliation succeed. Never perform the full-disk experiment on the shared host.

## Recovery

At 22:02 an approved systemd restart restored the queue with a new process ID. The service read existing jobs and accepted a new one. No database files were removed or replaced. The interrupted static job J‑7ac173d7a477 left partial samples. Its replacement is J‑77704e7f38eb. The first automatic reconnect and the first operator readd failed. Wireless debugging was advertising, but the device closed the handshake. This is a separate recovery step after a service restart.

At 22:07 the queue still held six shader jobs. Readd attempts J‑29f5a0513c7b, J‑6ad1d648280d and J‑a10d624b690d failed even after allowing five minutes for recovery. Cast1 advertised the endpoint but ended the secure handshake. Check Wireless debugging on the TV before retrying. The TV-side toggle alone did not restore access. One-time wireless pairing succeeded and the queue resumed. After a later transport error the coordinator recovered automatically. The final static run J‑83849304ac76 completed.
