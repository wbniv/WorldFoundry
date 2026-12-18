# Device performance tier and automatic smoke default

Status: **Parked at Will's request**, 2026-12-05. Do not implement this plan unless Will resumes it. Engine and host changes described here require Will's explicit permission before implementation. The existing level-settings mechanism is pre-approved. Related work: [Cloudgate Gompa review](2026-12-05-gompa-texture-review-and-flags.md).

## Problem and goal

Cloudgate Gompa runs below 30 FPS on cast1, especially when snow and chimney smoke are visible together. An earlier standalone smoke-off probe improved the five-second windows to roughly 24–30 FPS, but that does not establish the performance of the current full release or guarantee 30 FPS. Will proposes defaulting smoke off on Chromecast or on hardware below a suitable performance threshold, while keeping it available on more capable devices.

Provide a small shared capability that levels can use for their defaults. The first consumer is Cloudgate Gompa's chimney smoke. Identify actual capabilities or measured device classes rather than treating all Android, all TVs, all Chromecasts, CPU core counts, or reported RAM as equivalent. Keep a user override so someone can choose smoke regardless of the automatic recommendation. This feature is a default, not a promise of 30 FPS or a replacement for reducing rendering cost.

## Behavior

- Add **Chimney smoke: Auto / On / Off**, default **Auto**, to Cloudgate Gompa's existing level settings. Auto follows the device recommendation; On and Off are explicit and always win. On retains the existing time-of-day and house-visibility rules; Off hides the smoke and skips its per-frame animation. The snow setting and its appearance are independent.
- Establish a stable, read-only **performance tier** at startup: `unknown`, `constrained`, or `standard`. Initially classify the measured Chromecast HD cast1 as constrained; classify additional hardware only with evidence. A Chromecast name or Android TV alone is insufficient to classify all models. Hardware IDs and renderer strings are hints, not performance measurements; never claim an arbitrary CPU or GPU threshold has been validated without benchmark evidence.
- Auto turns smoke off for constrained and on for standard. For unknown hardware, default to On to preserve existing appearance, with an explicit Off option. Log the tier, classification source and chosen automatic value once per launch for diagnostics; do not expose serial numbers or upload device information.
- The tier and the resolved Auto value stay fixed for the session: no repeated benchmarking, periodic smoke toggles, or unexpected changes while watching. The user's selected Auto/On/Off must remain distinguishable from the resolved value and survive interruption or restart wherever level-settings persistence is supported. Verify actual persistence on each host rather than assuming it exists.

## Proposed implementation

1. **Classify in the host.** Define one small, platform-neutral enum and classification result with tier plus source. Android obtains the minimum available model/renderer information after graphics initialization and applies an evidence-backed table for cast1; use a conservative Unknown when evidence is unavailable. Expose a test override in test harnesses, not an end-user prompt. Do not run a costly benchmark on every launch. Document how to add a measured device or replace the table with a validated benchmark later.
2. **Expose read-only to Forth.** Add a host-to-engine capability path available before a level director's first tick and a bounded Forth word (provisional name `performance-tier@`) that returns `0=unknown`, `1=constrained`, `2=standard`. Wire both full engine and Forth test host, and document initialization, enum values and lifetime. An alternative existing mailbox may be used only after confirming it has an allocated, documented owner and is initialized before directors run; do not silently reuse a scratch mailbox. The host passes a classified result, not Android-specific names, to the level.
3. **Level setting and reference.** Replace the provisional boolean field with Auto/On/Off using the established settings object and regenerate OAD/header, actor metadata and settings-capability assets together. This is still development work; no compatibility migration is required unless a real persisted value from the provisional checkbox needs to be retained. Add an explicit, tested migration only if such a value exists and must be preserved.
4. **Forth behavior.** Resolve Auto once per activation, or derive the same stable result from the fixed tier each tick; explicit On/Off must take effect live. The intended logic, expressed as Forth-like pseudocode until the final API and generated field IDs are chosen, is:

   ```forth
   \\ setting: 0 Auto, 1 On, 2 Off; tier: 0 unknown, 1 constrained, 2 standard
   : smoke-enabled? ( setting tier -- flag )
     over 1 = if 2drop true exit then
     over 2 = if 2drop false exit then
     nip 1 <> ;  \\ Auto: off on constrained, on on standard/unknown

   \\ Existing morning/evening and house-present predicates still apply.
   chimney-setting performance-tier@ smoke-enabled?
   smoke-time? and house-present? and smoke-visible!
   ```

   Match the Python reference and the actual zForth VM; when smoke is off, skip both the render and its transform/opacity work. The pseudocode is a contract, not a claim that these names are existing words.
5. **Other platforms.** Provide an explicit Unknown implementation on desktop Linux, Windows, macOS, iOS and any other supported host until they have evidence-backed classification; Auto therefore retains smoke there. Make the API compile and test on all supported backends. Pixel and tablet must not inherit the Chromecast HD classification simply because they run Android. Test device classification independently of UI and level logic.
6. **Persistence and user choice.** Inspect existing level settings persistence on TV, launcher, Dream, touch and desktop before choosing storage. If missing, describe and implement the smallest shared host/engine change needed, rather than adding a Gompa-only preference store. User choice must win over automatic defaults across level changes and restarts; changing hardware classification must not overwrite a saved On or Off.

## Verification and delivery

- Unit-test classification for cast1, other Android TV models, Pixel/tablet, unknown/missing renderer and each non-Android fallback. Check enum initialization before the first level tick and Forth stack behavior for every tier.
- Test Auto/On/Off against every tier and verify morning/evening, visibility and skipped animation, live changes, persisted explicit overrides and defaults after interruption. Compare the Python model with the actual Forth VM. Regenerate schema, capability files and dependency graph inputs; check an unchanged repeat build does not rebuild the level or bundle.
- On cast1, capture matching Journey views with FPS visible and collect frame-window FPS, render/update time and draw counts for smoke On versus Auto/Off, with snow and all other settings held constant. Record the interval and camera/time-of-day differences. Check actual visual smoke, switching and persistence after restart. Do not report the old standalone numbers as the new full-release result or claim 30 FPS without measuring it.
- On cast2 when available, Pixel and tablet, verify classification, Auto, explicit On/Off and persistence through the coordinator. Check at least one desktop host's Unknown behavior. Device operations use the shared coordinator and respect reservations.
- Update the level README, HOWTO/developer docs and this plan with classification evidence, user-facing settings, generated dependencies and measured FPS. Preserve source assets and the 4096 × 4096 permanent page within cast1's 64 MB arena. Commit and deploy only after the applicable checks pass; list devices not yet verified.
