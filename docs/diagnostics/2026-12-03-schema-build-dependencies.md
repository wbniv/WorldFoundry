# Schema dependency probe, 2026-12-03

An isolated copy of the OAS directory from `/tmp/wf-incremental-audit-focused`
was used to compare the current `oas2oad` output with its copied `.oad` files.
This is diagnostic evidence, not a change to the checked-in schemas.

The probe ran the existing `oas2oad` binary with the copied `types3ds.s` and
`objects.lc` and the container-built `prep`, compiling each `.oas` that had a
corresponding `.oad`. Of 69 pairs, 43 matched byte for byte, 25 differed, and
`gold.oas` failed to compile. The latter reports an invalid narrowing
conversion; suppressing that error exposes additional invalid string-to-char
conversions, so suppressing the diagnostic is not a demonstrated fix.

For `plantedtanksettings.oad`, the copies have equal length and differ in one
byte. The catalog tool reports a `MovementClass` default of 0 in the copied
descriptor and 29 in the freshly generated descriptor. The latter comes from
the copied `objects.lc`. This probe does not establish which default is correct
or whether the source and descriptor in the main checkout are identical to the
copied snapshot.

Catalog comparisons of all 25 differing pairs found the same category of
semantic difference: only the `MovementClass` default changed. The failed
`gold.oas` conversion was traced to `prep` splitting a quoted help string at
the comma inside it, which shifts the following macro arguments.

With the proposed `prep` fix built in the isolated tree, `gold.oas` compiles.
The catalog then reports a Gold Value minimum of 0 from the source, compared
with 1 in the copied descriptor. This is a separate source/descriptor change;
the probe did not replace the descriptor in the checkout. Repeating the full
69-pair probe with the fix produced 43 byte-identical descriptors, the same
25 MovementClass differences, and the Gold difference; none failed conversion.
A later isolated snapshot of the current checkout, including the Advent
settings schema, compiled all 70 source/descriptor pairs successfully.

Before the selective-loading change, the level compiler read all compiled `.oad` files (except
`common.oad`), `objects.lc`, and `global_settings.inc`. The OAS conversion
also uses `types3ds.s`, `types.h`, nested includes and dynamically constructed
include names. The source descriptors are retained; generated descriptors are
used in a separate build view.

The proposed opt-in `WF_PREP_DEPFILE` trace records the actual files opened by
the preprocessor, including expanded include names. A traced Gold conversion
recorded `types3ds.s`, `types.h`, `gold.oas`, `objects.p`, and the included
actor, flag, common, mesh, movement, shadow, toolset and xdata blocks. The trace
and macro argument handling have focused regression tests.

`scripts/update-schema-cache.py` is a per-schema cache using
that trace. In an isolated tree, a Gold schema build ran once, skipped an
unchanged invocation, and rebuilt after its source changed. Its tests also
exercise changed include selection and failed builds without replacing the
previous output. The cache writes under `build-docker/schema-cache/`, leaving
checked-in descriptors untouched.

An isolated container test mounted a read-only copy of the schema directory
over `/src/wfsource/source/oas`. Its Gold descriptor hash matched the generated
cache copy and differed from the checkout copy. This shows that the container
can consume an overlay without changing the checked-in descriptor.

`run-with-schema-view.sh` prepares and mounts a reusable view for a host
command. Its isolated container test resolved the generated Gold
descriptor; a second invocation reported the preprocessor and every schema up
to date. It rejects an existing OAS-directory mount instead of hiding it. The
Aquarium, Clocks, Seahorse and Planted build entry points now use the wrapper;
the resulting descriptor differences still need device validation.
Schema preparation now also regenerates each native header into a temporary
directory and compares it with the checked-in `.ht`. The object registry is
checked against its source macros in the same way. A stale or missing native
file stops the build without modifying it; both checks cache their actual
preprocessor inputs. The isolated current-source snapshot passed these checks.
An isolated Planted task was then run through the automatic wrapper. A
comment-only `.oas` change rebuilt its schema but left the level and bundle up
to date. Changing the Hold seconds default from 120 to 121 in the isolated
source rebuilt that schema and level, and the resulting APK's settings asset
reported 121. The checkout's source and descriptor were not changed by this
test.
The full isolated WF Clocks APK also built successfully with the generated
view, and its packaged bundle, roster and both native ABIs passed their checks.
That build is not device acceptance.

A follow-up built Planted Tank in the isolated tree with only the regenerated
`plantedtanksettings.oad` substituted through that overlay. The build detected
the changed schema and repacked its bundle; a second invocation skipped the
atlas, level and bundle. Comparing that bundle with the previously packaged
isolated APK found equal lengths and one changed byte, 0 → 29. The descriptor
comparison above identifies that same change as the MovementClass default.
This is build evidence, not a device acceptance test.

A complete generated-schema view was then tested against the same Planted
build. The then-broad schema input list rebuilt the level because other
descriptors differed, even though its standalone output did not change and
the bundle was correctly skipped. This demonstrates remaining unnecessary
work, subsequently addressed for these level nodes as described below.

`level_schema_inputs()` now discovers class descriptors from a level export and
includes the shared Actor, LevelObj and LevelSettings descriptors. It falls
back to all compiled schemas when the export cannot be read. The compiler's
build path now loads those exported and shared classes rather than parsing
unused descriptors; decompilation still loads the complete roster. The Planted
node refreshes its class list after a build. Its isolated build was byte-identical
to the prior compiler output, and changing an unrelated Cuckoo descriptor
left the Planted atlas, level and bundle up to date. The Aquarium, Clock,
Seahorse and Aquarium Dream nodes now use the same exported-class tracking; a
real Blue Shrimp build also stayed up to date after the unrelated Cuckoo
descriptor changed. Missing or incomplete level exports fall back to all
compiled descriptors.

Further isolated tests exercised selective schema views. Once a successful
level's inputs and outputs are verified, its task prepares just the exported
classes plus audited direct reads; a stale level requests a complete view and
retries before running its generator. An unrelated schema edit left Planted
(14 schemas), Advent (13), Clocks (30) and the Seahorse grid (12) up to date.
Changing Advent's Snowfall default rebuilt both Advent levels and their two
bundles, while changing Lava Lamp's color default rebuilt only that clock and
the Clocks bundle. These were disposable source edits in the audit tree, not
release builds. Complete-view fallback can still compile unrelated changed
schemas when a level needs regeneration, so the dependency audit continues.

The full isolated Aquarium APK task was also repeated with an unrelated Advent
schema edit. Both the canonical tank step and the Dream step prepared 18 schemas;
all 12 tanks, 12 Dream variants and their bundles stayed up to date. After the
native build was brought current, a second APK invocation reported Gradle's
package task up to date and passed the packaged bundle and roster check. Gradle
still ran five configuration, native or lint checks. The unrelated schema edit
was restored afterward.

A subsequent Seahorse test changed CamShot's default and an unrelated Advent
schema at the same time. The selective view rebuilt only `camshot.oad`, then the
grid; its unchanged resulting bundle was skipped. Both temporary edits were
restored. Seahorse and Aquarium Dream variants derive their class lists from an
unchanged exported level and can take this schema-only path. Other changes
still require the complete-view fallback.

The Aquarium Dream path was tested the same way: a temporary change to the
Discus palette default, alongside an unrelated Advent schema edit, rebuilt
only the Discus descriptor, its Dream level and the Dream bundle. The other
eleven Dream levels stayed up to date. Both edited source files and the test
header were restored in the isolated audit tree.

`scripts/schema_access.py` is a build-tool prototype for observing OAD opens
in Linux with inotify, including reads made by child processes. It fails closed
on queue overflow or loss of the watched directory. Its tests cover child and
grandchild reads, failed child processes, overflow and a moved directory; a
real `wf_attr_edit` catalog invocation was also observed opening CamShot's
descriptor. A build node can opt into the watcher: it rejects outputs if the
generator opens an unprepared descriptor or exports a newly unprepared class,
and writes a retry request. Planted now uses this path: an isolated generator
probe opened an additional Advent descriptor, retried with 15 schemas instead
of the complete set, then retained that direct read as an input. A second
probe changed that descriptor's default and rebuilt Planted without compiling
an unrelated Cuckoo schema. The temporary source and schema edits were restored.
The other generator entry points are now configured to use the same tracing
and retry mechanism. An isolated Advent test changed its generator while an
unrelated schema also changed: only 13 relevant schemas were prepared, both
levels rebuilt, and their unchanged bundles were skipped. A further probe read
a new descriptor, retried with 14 schemas, and recorded that read for both
levels. The probe edits were restored. Full-view fallback remains for missing
initial evidence or an incomplete trace.

An isolated Aquarium test changed a Shrimp Forth input alongside an unrelated
Cuckoo schema: the tank rebuilt using its 13 prepared schemas without compiling
the Cuckoo descriptor. A second probe made the generator read a new descriptor;
the task retried with 14 and recorded that read. Seahorse likewise recorded a
newly observed descriptor. In the Dream build, a Shrimp-only script edit rebuilt
that variant and its bundle while the other eleven stayed up to date. Probe
source edits were restored; these outputs are test artifacts, not releases.

The Clocks test changed only Mirror and Haze's generator alongside an unrelated
Advent schema. Only Mirror and Haze rebuilt and the unchanged bundle was reused;
30 relevant schemas were checked. A further probe read a new Planted schema,
then retried with 31 and recorded that read. The temporary edits were restored.
