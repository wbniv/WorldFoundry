# Screensaver incremental builds

Status: implemented, verified in isolated builds, committed and pushed on
2026-12-03. The
[build HOWTO](../howto/rebuild-aquarium-and-clocks.md) has the commands and
operational details.

The Aquarium, Clocks, Seahorse, Planted Tank and Advent APK tasks update their
level and bundle inputs before Gradle packages them. Content-based nodes track
the relevant sources, options, tools, generated assets and outputs. Schema
views compile relevant descriptors; observed schema reads are retained as
dependencies, with a complete-view fallback when selective evidence is missing
or a trace is unreliable. Bundles are repacked only when their inputs change.
Individual Aquarium level tasks use the same nodes; explicit host builds remain
available as described in the HOWTO.

Verification covered all five APK build families in an isolated copy, repeated
no-change builds, relevant and unrelated schema edits, newly observed schema
reads, and a shared Clock Forth dependency. Aquarium's individual Shrimp and
canonical tasks were also checked with changed generator options and repeated
unchanged builds. The focused follow-up suite passed 56 tests. Detailed schema
probes and their limits are in the [diagnostic](../diagnostics/2026-12-03-schema-build-dependencies.md).

The first build, missing state or an unreliable schema trace can require a
broader build. Gradle can still perform inexpensive checks on unchanged inputs.
The isolated outputs are test artifacts, not release builds. Generated schemas
can change packed values, so final APKs still need the normal target-device
verification before release; the dependency audit does not establish visual or
performance acceptance.

Implementation commits `d0069369b` and `ec0a17e4a`, and the plan and HOWTO
updates, are on `origin/2026-new-level`. Before release, build the final APKs
from the intended source revision, freeze the artifacts and verify them on the
target devices. Deployment and visual and performance acceptance remain open;
the isolated build probes do not establish their status.
