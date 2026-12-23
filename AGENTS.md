# IFF structure diagrams

For IFF chunk layouts in documentation, use nested IFF boxes through the shared
`../python-tui-lib/scripts/iff_svg.py` helper. In Markdown, use `iff` code fences
with the shared `task md` renderer; keep executable IFF source examples as code.

# Mathematical notation

In plain-text mathematical notation, use `_` for subscripts and `^` for
superscripts, as in TeX: `T_half` and `x^2`.

# Colour swatches in documentation

Will's standing preference (2026-12-22) is to show a visible colour swatch
beside every colour value in human-readable documentation, tables, diagrams
and reports. This includes hex, RGB(A), linear RGB, HSL, HSV/HSB, LSV,
CMYK, Lab, OKLCH and other colour formats. Keep the original value and
colour space readable. Use the corresponding sRGB preview, label approximate
conversions and show transparency over a checkerboard. For executable code
and raw data, put matching swatches in an adjacent legend. Verify the
swatches in the rendered output.

# Blender and runtime visual fidelity

Will's standing preference (2026-12-22) is that what artists see in Blender
should match World Foundry at runtime as closely as reasonably possible.
Apply this to the whole scene, including lighting, materials, camera framing
and animation. Prefer native Blender controls that preview the intended result.
Preserve authored values through export and runtime initialization. When a
runtime effect needs an approximation, make the preview useful and document
the visible differences. Keep [editor volumes](docs/level-building.md#blender-volume-colours)
wire-only and out of Blender renders. See [lighting comparisons](docs/howto/lighting.md#compare-blender-and-runtime).

# Physical device status

Will's standing instruction (2026-12-15): physical devices can be controlled
independently of an agent, so status reports are snapshots, not authoritative
evidence of a device's present physical state or availability. Recheck current
conditions and make an appropriate connection attempt when needed before drawing
conclusions or asking Will to intervene. Respect ownership and reservations;
for shared Chromecast devices, use the coordinator and its recovery policies.

# Shared Chromecast testing

In human-readable prose, tables and rendered job labels, write coordinator
job IDs with a nonbreaking hyphen (U+2011), for example `J‑0692359b671d`,
so the ID cannot split across lines. Preserve ASCII `J-` in commands,
machine-readable data, filenames, paths and URLs because those bytes are part
of the executable identifier or reference.

## Engine changes require explicit permission

Will's standing authorization (2026-11-24): new level settings objects and
their settings fields, registration and generated schema/header files are
pre-approved. This authorization covers the established level-settings
mechanism; unrelated engine changes still require explicit permission.

Will requires discussion and explicit permission before modifying any World
Foundry engine code. Authorization to implement a level, asset, animation or
plan does not authorize engine changes. Read-only engine investigation is fine;
prepare a concrete proposal describing the required engine changes and obtain
permission before editing engine code. Continue authorized asset/script/tooling
work independently when possible. This applies to every platform/backend.
Prior authorization for engine changes already made on a branch carries through
when merging those same changes; do not request it again merely for the merge.
New engine changes beyond the authorized branch work still require permission.

## Performance comparisons

Will's standing preference (2026-12-22) is to optimize the worst case players
actually encounter. Profile representative gameplay with the camera moving.
Identify the slowest repeatable stretches and frame spikes, then replay the
same route, timing and settings to verify improvements there. Report those
results alongside the full run so an average cannot hide a regression.
Use still views for controlled diagnostics and image checks. Optimize for a
stationary camera only when it represents an actual worst case in normal use.

Will's standing instruction (2026-12-05): put each independently tested level
feature on a live level setting, so performance comparisons can switch it in the
same running build while matching the camera path and other settings. Show FPS
and record the settings and measurement windows. Preserve normal scene defaults.
If a particular comparison cannot be switched using the existing engine,
document the limitation and seek permission before modifying engine code.

## Commit completed work

Will's standing instruction (2026-12-23) is to commit each completed, verified
phase before starting the next phase or reporting completion. This includes
small fixes, documentation, plans, tests, assets and follow-up edits. Commit
without waiting for a prompt. A reminder that changes are uncommitted still
leaves the task unfinished.

Review the diff, isolate the relevant paths or hunks and preserve unrelated
staged and unstaged changes. Verify the resulting commit. If a check fails,
address it and retry. Explain any blocker that prevents completion. Honor
explicit requests to leave work uncommitted. Push and merge remain separate
actions.

## Worktree lifecycle

Work in the main checkout and on the mainline development branch by default.
Create a separate branch or worktree only when needed to avoid conflicting
parallel feature work in the same project. When creating one, record its purpose
and intended integration branch.

A request to merge signals that development should return to the integration
branch, even if further testing or refinements remain. After merging, preserve
unique changes and useful evidence, check ignored files and active use, and
remove the temporary worktree and merged local branch once accounted for.
Continue subsequent testing and refinements on the integration branch. Report
anything that prevents cleanup, with a reason and next step.

A topic change alone is not a signal that work is complete, paused permanently,
or ready to merge or delete; Will may switch between topics and return later.
Preserve unfinished work and avoid disruptive cleanup when its status is unclear.

For JavaScript/CSS shipped in TV WebViews, support Chromium/WebView 91 as the
current minimum: cast2 was measured at 91.0.4472.114 on 2026-10-05. Do not infer
browser API support from Android version, target SDK or desktop browser tests.
Avoid unguarded post-91 APIs (including Array/String/TypedArray `.at()`); use
compatible operations or tested feature-detected fallbacks. Consult
[the WebView compatibility reference](docs/reference/chromecast-webview-compatibility.md)
and test actual gameplay on cast2, including held/released directional input.

When asking Will to run a diagnostic command, save its output to a file (prefer
`docs/diagnostics/`), print the destination, and read it directly afterward.
Do not require Will to copy large terminal output into the conversation.

Will permanently authorizes ordinary app installation, launch, input, capture,
profiling and lifecycle tests on these dedicated devices. Do not ask Will for
recurring permission to use them. Coordinate complete sessions through the
shared service, using `task chromecast:*`.

Will can reserve devices for personal use with `task cast1:reserve` or
`task cast2:reserve` and release them with the corresponding `:release` command.
Respect reservations shown in queue/status. Do not release or create personal
reservations on Will's behalf from an agent session; his terminal owns them.
Will authorizes background installation during video playback (2026-10-04).
Use only `WORKFLOW=install`: it preserves the reservation, rejects updates to
the foreground app, and never launches an app or sends input. All interactive
test workflows remain blocked by a personal reservation.

- `chromecast-test-01`: Chromecast HD, Android 14, serial `2628105GN0GT7C`.
- `chromecast-test-02`: Project Room, Chromecast (`sabrina`), Android 12,
  serial `26031HFDD67QH7`.

Build/freeze the APK locally before submission. Select `DEVICE=...` or
`POOL=chromecast-test`; submit/check/profile/record uses a single owned session,
including cleanup. Check `task chromecast:queue`, follow `task chromecast:watch
JOB=...`, and download with `task chromecast:evidence JOB=... OUT=...`.
Communicate with the owner using `task chromecast:message JOB=... TEXT='...'`.
Closing a watcher does not cancel a job. Cancel only your own submitted job.
Do not use raw Chromecast ADB, parallel worktree locks, copied device harnesses,
or direct phone-controller commands outside coordinator ownership. An
unavailable coordinator does not authorize a direct-control fallback.

For reconnect use `task chromecast:readd DEVICE=...`. Device 01 uses native
wireless debugging; device 02 uses USB debugging and verified TCP/IP ADB.
Pairing codes must be entered at a secure interactive prompt, never committed,
logged or placed in Task arguments. Factory reset, account changes, unrelated
data deletion and security disabling are outside ordinary test authorization.

Deployment/verification status and temporary development instructions:
[coordinator documentation](docs/device-coordinator.md). The instructions here
are guidance; protected service access and runtime policies enforce ownership.
Do not call the deployment enforced until its bypass checks pass.

## Game performance reporting

For video-game performance, lead with frames per second over time. When timing is needed, express it in scanline equivalents, use the word “scanlines” (not “lines”), state the reference display refresh rate and scanline count, and distinguish normalized equivalents from measured physical scanout.

Gameplay screenshots may show an FPS counter, including screenshots used for
internal review or in-game title art. Will wants the counter removed when an image
is intended for external publication, such as a magazine or website.
