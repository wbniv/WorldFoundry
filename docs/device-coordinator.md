# Chromecast coordinator client for World Foundry

The shared service now belongs to the independent private repository
[wbniv/chromecast-coordinator](https://github.com/wbniv/chromecast-coordinator),
checked out at `/home/will/chromecast-coordinator`. It owns service code,
reviewed validators, capture helper, deployment, host policy and shared tests.
World Foundry owns APK builds, level/variant preparation and thin producer shims.

The existing installation was upgraded in place. Operational paths remain
`/opt/wf-device-coordinator`, `/etc/wf-device-coordinator`,
`/var/lib/wf-device-coordinator` and `/run/wf-device-coordinator`. Database,
client credentials, enrollment, ADB keys, queue, reservations and evidence are
retained. No second scheduler or device identity is introduced.

## Device sessions

Build/freeze the APK locally, then use the familiar Task commands:

```sh
task chromecast:devices
task chromecast:queue
task chromecast:check DEVICE=chromecast-test-01 APP=aquarium APK=/path/frozen.apk
task chromecast:submit DEVICE=chromecast-test-02 APP=bomberman WORKFLOW=install APK=/path/frozen.apk ASYNC=true
task chromecast:watch JOB=J-example
task chromecast:evidence JOB=J-example OUT=docs/diagnostics/example
task chromecast:message JOB=J-example TEXT='Please finish when convenient'
```

DEVICE may select multiple IDs or `all`, or use POOL instead. Multi-device
submissions create batches; watch/status/evidence/cancel accept BATCH. Closing
a watcher does not cancel a job. Cancel only your own submitted jobs.
Use `ASYNC=true` to submit without waiting. Check/profile/record/capture/readd
retain their existing Task names, variables, evidence locations and literal
message handling. Pairing codes belong only in secure interactive prompts.

### Temporary test APKs

When preparing a spike or profiling APK, record its exact package ID, purpose,
target devices and whether it is temporary. Prefer reusing one clearly named
test package for successive variants when it is safe to replace, instead of
installing a new package for every comparison. Give temporary apps a distinct
launcher label that identifies the experiment; copied Tide Spike manifests
must not all appear as “Tide Harbour spike”.

At the end of the experiment, download the evidence, identify the installed
temporary packages and check whether another session still needs them. Queue
explicit coordinator `uninstall-package` jobs for the identified packages when
their removal is authorized; follow each job through completion and verify its
result. Uninstalling also deletes the app's saved data. Never remove a selected
screensaver, an on-screen app or another session's active test package. Record
any retained packages and the reason so a later cleanup can distinguish them
from abandoned experiments. This is a producer/session cleanup responsibility;
the coordinator's normal job cleanup does not automatically uninstall APKs.

**Recovering from insufficient storage on any APK update** · When Android reports
`INSTALL_FAILED_INSUFFICIENT_STORAGE`, Will authorizes uninstalling and reinstalling
the affected app without another confirmation. This can erase its settings and
saved data. Have the verified replacement ready before removing anything.

1. Check the queue and reservations. Record the installed package, selected
   screensaver and available settings. If the target is selected, temporarily
   select another installed provider. Check that the target has left the screen
   and that no other session is using it.
2. Use the coordinator to uninstall only that package and verify removal.
   Install the frozen APK, compare the installed SHA-256 and check the launcher.
   Leave other apps and their data alone.
3. Restore the original screensaver selection and check the saved settings
   against the earlier snapshot. Report anything that could not be restored.

APK defaults remain here: Aquarium/other game flavor release outputs and verified
Bomberman/Prime Numbers build receipts. Explicit APKs or recipes override them.
The standalone client requires explicit artifacts and does not infer game paths.
App installers check advertised protocol/workflow/validator capabilities before
submitting; they never copy adapters or run sudo to upgrade the shared service.
Legacy profile and Android routing scripts use the installed client API through
`scripts/wf_device`, retaining only World Foundry producer helpers there.

### Multiple APKs in one command

`submit WORKFLOW=install`, `check`, `profile`, `simpleperf` and non-interactive
`record` accept complete APK paths after `--`. Each distinct app and selected
device gets an ordinary owned job within one durable batch. Package names come
from APK manifests and must match the coordinator's registered applications.
This requires client and service capability `multi_apk_batches: 1`; older
services reject the request before uploading inputs or creating jobs.

```sh
task chromecast:submit WORKFLOW=install DEVICE=chromecast-test-01,chromecast-test-02 -- /build/aquarium.apk '/build/baseline release.apk'
task chromecast:watch BATCH=B-example STAGE=install
task chromecast:watch BATCH=B-example
task chromecast:evidence BATCH=B-example OUT=docs/diagnostics/app-batch

task chromecast:check DEVICE=chromecast-test-01 VALIDATOR=poke-resume -- /build/condo.apk /build/qbert.apk
task chromecast:profile DEVICE=chromecast-test-01 RUNS=3 -- /build/condo.apk /build/qbert.apk
task chromecast:simpleperf DEVICE=chromecast-test-01 DURATION=10 -- /build/condo-profileable.apk /build/qbert-profileable.apk
task chromecast:record DEVICE=chromecast-test-01 DURATION=10 -- /build/condo.apk /build/qbert.apk
```

Use an explicit `DEVICE` or device list. `DEVICE=all` resolves once and prints
the enrolled targets, including phones; `POOL` is unsupported for APK lists.
Do not combine positional paths with scalar `APK`, `RECIPE`, or a global `APP`
for several apps. Existing `APP=... APK=...` commands retain their behavior.
In World Foundry, `chromecast:install` remains the host-coordinator deployment
alias; app installation uses `chromecast:submit WORKFLOW=install`.

For different per-app options, save a recipe and use
`task chromecast:check DEVICE=chromecast-test-01 RECIPE=/path/checks.json`:

```json
{
  "workflow": "check",
  "items": [
    {"app": "aquarium", "apk": "/build/aquarium.apk", "validator": "menu-back"},
    {"app": "baseline", "apk": "/build/baseline.apk", "validator": "baseline-settings"}
  ]
}
```

Items inherit the workflow and common options. Allowed item fields are `app`,
`apk`, `validator`, `scene`, `duration`, `warmup`, `runs`, `trace`, `frequency`,
`callgraph`, `record`, `reinstall`, `require_abi` and `input_script`; each workflow
still enforces its schema. Item targets/workflows and unknown fields are rejected.
`menu-back` requires Aquarium; Baseline diagnostic checks require a diagnostic
APK, and simpleperf requires a profileable or debuggable APK.

The bounds are 32 items, 128 app/device jobs, 32 MiB per APK and 256 MiB of unique
APK bytes. All files are frozen and validated before admission; no child is
accepted if any item fails. Split APKs and duplicate packages are rejected.
Use `variant-benchmark` for labelled builds of one app plus its restoration APK.
Interactive recording/input, capture, reconnect and configuration do not accept
APK lists.

Installation and launcher verification have separate results. A reservation can
hold launcher verification while later background installs continue.
A newer install of the same app on the same device replaces one still waiting:
the older job ends `superseded` and never runs. Submit it again if you still need it.
`STAGE=install` returns when all installations succeed or fail and prints the
installed and launcher-verified totals; default watching waits for complete
workflows. A failed child does not cancel unrelated children. Recovery and
cleanup gates still apply, and there is no cross-app rollback.

Launcher verification wakes the device and gives a showing Dream a bounded time
to leave before it starts HOME. If verification still fails, the job ends
`failed` with `launcher-home-occluded` or `launcher-unverified`, keeps its
installation, and does not fence the device.

The `refreshing-launcher` phase can include multiple launcher scans and retries;
its duration alone does not establish that a job is stuck. Follow the job to a
terminal result and inspect `launcher/result.json` and its captured views before
diagnosing the cause. Report installation separately from launcher verification:
an installed APK may have an unverified tile, and a successful direct app launch
does not verify launcher artwork.

Use `BATCH` with status/watch/evidence/cancel. Evidence is stored under
`item-NN/device/job`, with a batch manifest. Cancellation affects only your
unfinished jobs and preserves completed installs. Closing a watcher never
cancels work; messages still require an explicit `JOB`.

See the [implementation plan](plans/2026-10-19-chromecast-multiple-apk-commands.md) for rollout status.

## Aquarium screensaver

The separate `android/screensaver` APK runs a live aquarium level Dream and a
fullscreen launcher activity. It selects one tank of the
[roster](../wflevels/aquarium-menu.manifest) at Dream startup,
using the tank choice exposed by the selected Dream to the coordinator tray.
It has no phone-controller prompt, QR code, or phone server. Build and freeze
its APK locally, then use the
reviewed coordinator workflow to check natural idle activation on each TV:

As of 2026‑10‑18, the live screensaver APK with SHA-256
`99fdfce1cde44b45f6037aa4048dfb348b18929847feb4bf567acf9490317a94`
is installed and its Dream selected on both test Chromecasts. The
[implementation plan](plans/2026-10-18-aquarium-screensaver-player-and-tray-settings.md)
records the tank, tray and motion checks. The
[one-minute video archive](diagnostics/aquarium-screensaver-video-archive-2026-10-18/index.html)
covers all eight tanks, including both Planted Tank water types. The earlier
[investigation](investigations/2026-10-17-chromecast-screensaver-from-a-level.md)
records the video predecessor's deployment.

To test cast1 by eye, press Home on its remote and leave the TV idle. Its
recorded `screen_off_timeout` is 600,000 ms (10 minutes), Dreams are enabled,
and the aquarium Dream is selected. The aquarium should appear during that idle
period. Press a remote key to wake it. Opening **World Foundry Aquarium Screensaver** from
the Apps row tests its fullscreen launcher, not automatic Dream activation.
For a repeatable Dream capture through the coordinator, run:

```sh
task chromecast:queue
task chromecast:submit DEVICE=chromecast-test-01 APP=aquarium WORKFLOW=dream-check APK=/path/frozen-screensaver.apk ASYNC=true
task chromecast:watch JOB=J-example
task chromecast:evidence JOB=J-example OUT=docs/diagnostics/screensaver-cast1-check
```

Replace `J-example` with the submitted job ID. Review `dream.png` and the
receipt in the evidence directory. The workflow uses a temporary six minute
idle timeout and restores the prior settings and foreground when it finishes.
It does not remove cast1's persistent aquarium Dream selection.

```sh
task chromecast:submit DEVICE=chromecast-test-01,chromecast-test-02 APP=aquarium WORKFLOW=dream-check APK=/path/frozen-screensaver.apk ASYNC=true
task chromecast:watch BATCH=B-example
task chromecast:evidence BATCH=B-example OUT=docs/diagnostics/screensaver-dream
```

`dream-check` temporarily selects the Dream and restores each device's original
screensaver settings afterward. After reviewing its screenshot and the device's
original component, persistent selection uses
`task chromecast:configure DEVICE=chromecast-test-01 CHANGE=aquarium-screensaver`.
For a device whose recorded original was Google Backdrop, use
`CHANGE=google-tv-ambient` to undo that selection. Device 01 also required
`CHANGE=allow-standby` because its previous powered setting kept the display
awake; `CHANGE=stay-awake-while-powered` reverses that specific change.
See [the investigation](investigations/2026-10-17-chromecast-screensaver-from-a-level.md)
for build isolation, evidence and distribution limits.

## Planted Tank screensaver

A third `android/screensaver` app (`org.worldfoundry.plantedtank`, flavor
`planted`): the planted tank alone, growing from seedlings to a full canopy,
then replaced by a new tank. See the
[plan](plans/2026-10-21-planted-tank-screensaver.md) and the
[app README](../android/screensaver/README.md#planted-tank).

```sh
task build-planted-level   # level + bundle, linked into the flavor
task build-planted-apk     # build-planted-level, then both ABIs
task test-planted-screensaver
```

The APK lands at
`android/screensaver/build/outputs/apk/planted/release/screensaver-planted-release.apk` (a Release build since 2026‑11‑10).
The Chromecasts need its armeabi-v7a library; the build includes it.

Parameters (`water`, `seed`, `speed`, `hold`) take two command shapes. Activity
extras apply to that run only; the settings provider saves values for the Dream. On the dedicated TVs, use the coordinator's owned Settings workflows:

```sh
task chromecast:screensaver-setting DEVICE=chromecast-test-01 SETTING_ID=31.130 VALUE=1
task chromecast:screensaver-show DEVICE=chromecast-test-01 OVERRIDES='{"31.130":"1"}'
```

Here `31.130` identifies the PlantedTankSettings actor (owner 31), OAD field 130 (Water type), and `1` is
Saltwater. The owner/field IDs and labels come from the app's `getCapabilities`
document, generated from the actor OAD by
`scripts/gen-settings-capabilities.py`. The provider authority is declared in
the APK manifest. The coordinator has a separate package allowlist for APK
admission; Settings fields are discovered from the provider rather than copied
into that list. The `screensaver-show` override applies to one launch and does
not change the saved Dream setting.

## Reservations and recovery

Will's terminal owns personal reservations. Use `task cast1:reserve` /
`task cast1:release`, or cast2, with optional REASON. Agents must never create or
release these on his behalf. Interactive workflows wait behind reservations.
`WORKFLOW=install` alone may install in the background: retain the reservation,
reject updates to the foreground app, never launch or send input.

Use `task chromecast:readd DEVICE=id` for recovery. Verified discovery hints may
be supplied with ADDRESS when needed. Device 01 uses native wireless debugging;
device 02 uses USB debugging with verified TCP/IP ADB. Respect ownership and
recovery gates. No raw Chromecast ADB, parallel locks, copied harnesses or direct
phone control outside coordinator ownership; downtime grants no fallback.
Factory reset, account changes, unrelated deletion and security disabling require
separate authorization.

### Cast1 recovery when Wireless debugging stops advertising

An Aquarium Dream can still be visible on the TV while cast1 loses its debugging
connection. A black screenshot taken at Dream startup does not establish that the
TV is black. If a job ends `recovery-required` and an owned readd reports
`device-not-found-on-network`, use the coordinator's **Next** diagnosis; do not
repeat readd without changing the TV condition.

**KDE tray:** Open the tray → **Devices** → **chromecast-test-01** → **Diagnose**.
The device card and dialog show the coordinator's connection diagnosis and next
action. On the TV, go to **Settings → System → Developer options → Wireless
debugging** and turn it on if off. If it is already on but no debugging service is
advertised, first confirm **Settings → Network & Internet** shows Wi-Fi connected,
then turn Wireless debugging off and back on. Use **Readd…** once after that
change and wait for the result.
The device should become **ready** with no pending cleanup. If readd says pairing
is required after the fence has cleared, an authorized operator can use
**Pair…**: leave the TV's **Pair device with pairing code** screen open, enter
its temporary address and port and six-digit code in the masked dialog, then
press **Readd now**. The pairing port is different from the normal connection
port. **Pair currently refuses submission while a recovery fence remains**;
if it reports `pairing-not-grantable`, stop and ask the coordinator
administrator to resolve that recovery state. This is a coordinator workflow
gap, not a bad pairing code. The Pair dialog clears the code before submission;
if its fields become active again with no accepted job ID, read the message below
the fields. That means submission failed before the TV could check the code.
If **Pair…** is unavailable, the operator may lack
pairing authorization. Do not put the code in chat, a command argument, or a
file. If readd fails, refresh **Devices** and use **Diagnose** again: the next
action may have changed. Check the TV's network connection if the new diagnosis
says Cast is unreachable.

**Command line:** From this repository, inspect the diagnosis and recovery
obligation, change the TV setting as above, then make one owned recovery attempt:

```sh
task chromecast:devices
task chromecast:queue
task chromecast:readd DEVICE=chromecast-test-01
task chromecast:queue
```

The final queue should show cast1 **ready** and no pending cleanup. If the readd
reports `pairing-required` after the fence clears, follow the administrator's secure
[pairing procedure](https://github.com/wbniv/chromecast-coordinator/blob/main/docs/operations.md#capture-and-reconnect)
from the coordinator checkout; it uses a hidden prompt and a temporary pairing
target. Pairing is only needed when readd reports it. Pairing admission currently
rejects a device with an unresolved recovery fence. A repeated
`device-not-found-on-network` result means the TV still is not advertising
Wireless debugging or another specific connection condition remains. Read
`task chromecast:devices` and stop unchanged retries. A successful readd
reconciles the earlier job's pending foreground cleanup before new tests run.

## Service administration

A queued job left by another owner cannot be cancelled by the operator or by
another session. `task coordinator:cancel-queued:window -- JOB` (from the
coordinator checkout, dry run unless `--confirm`) cancels named queued jobs with
a recorded reason; it never changes recovery obligations. See the
[administrator cancel plan](https://github.com/wbniv/chromecast-coordinator/blob/main/docs/plans/2026-10-23-administrator-cancel.md).

Prepare and review releases in the standalone project. Its deployment runner
saves a transcript and uses the root-owned upgrade helper, draining complete
sessions, taking SQLite/configuration backups, verifying readiness and retaining
safe rollback/maintenance state on failure. See the standalone
[deployment guide](https://github.com/wbniv/chromecast-coordinator/blob/main/docs/deployment.md)
and [operations guide](https://github.com/wbniv/chromecast-coordinator/blob/main/docs/operations.md).

`task chromecast:install` is a compatibility alias for that project's reviewed
upgrade runner; pass `--source RELEASE --review REVIEW` via CLI arguments after
preparing the review. Fresh provisioning is separate and belongs to the new repo.
Historical Bomberman deployment paths/reviews in older plans are archival.

See [migration plan](plans/2026-10-06-standalone-chromecast-coordinator.md) and
[extraction evidence](diagnostics/coordinator-extraction-20261006/receipt.json).
Host bypass verification remains pending; do not claim enforcement until those
checks pass. The GitHub repository stays private through the full acceptance and
publication review.
