# Pixel touch cancellation investigation

The failed Pixel recording J‑d44eab80d7a1 aborted before a successful input
edge. Its touch timeline records `ANCHOR` followed by `ABORT,touch-helper-error`;
the cancellation recovery timeline records `CANCEL,...,0`. Recovery job
J‑9315e511c2cc then ran the cancellation helper and received exit 137, so the
coordinator could not prove release. A verified reboot later cleared the
fence. The subsequent J‑ca07ff217f24 failure was on an older helper: Android's
UiAutomation callback thread crashed because the main Looper was missing;
the coordinator agent reports that the 0.1.69 helper addresses that startup
problem, with JVM and container tests passed, but no successful live touch
and ordinary cleanup yet.

The recovery implementation in `WfTouchScore.java` constructs a contact map
from every ID in the score, then injects `ACTION_CANCEL`, even if the recorded
execution had not established any successful down event. A cancellation
without a corresponding active injected stream is a plausible reason for a
rejection, but the available `CANCEL,...,0` evidence and exit status do not
identify the Android rejection cause. The helper catches `RuntimeException`
without recording its type or message. Do not treat the absence of a recorded
down as proof of release if the timeline can be incomplete or the injection
result uncertain.

The coordinator follow-up should instrument the cancellation result and
exception safely; test cancellation after a verified down, before any down,
after a verified up, after a crash with a complete journal, and with an
incomplete or ambiguous journal. Preserve the fence whenever release cannot
be proven. Exercise ordinary cleanup on a real Pixel with the deployed helper,
including video, verified down/move/up and a cancellation/recovery case,
before saying recovery works without reboot. The coordinator agent owns that
implementation and deployment; no direct device or fence bypass is permitted.
