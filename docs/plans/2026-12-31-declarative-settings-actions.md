# Declare settings actions in OAS

31 December 2026 · Parked at Will’s request · Follow-up to [retiring RP01](../investigations/2026-12-31-rp01-cleanup.md) · Engine implementation requires Will’s approval.

**Let an author declare a button beside the settings it acts on.** OAS supplies its key, label, help and where it appears. The selected object supplies the behavior. Start by moving the Planted Tank selector’s two buttons out of C++. Prove that a second object can use the same mechanism before adding script support.

## What the author writes

Proposed addition near the end of [plantedtanksettings.oas](../../wfsource/source/oas/plantedtanksettings.oas), after the existing sheets and before `TYPEFOOTER`. The macro is new. This example is a design, not compilable today.

```text
PROPERTY_SHEET_HEADER(Actions,0)
    TYPEENTRYACTION(regenerate,Regenerate,SELECTOR,"Start the tank with the seed shown above")
    TYPEENTRYACTION(random-seed,New random seed,SELECTOR,"Choose a new seed and start the tank")
PROPERTY_SHEET_FOOTER
```

The label can change without changing the handler. Editing a label requires rebuilding the descriptor and its consumers. Changing what a button does requires changing its native handler or the receiving level script. A button press never writes a button value into the actor.

| User input in the selector | Seed used | What happens after the form closes |
|---|---|---|
| Apply or Back from the form | Keep the edited seed | Return to the menu with the current selection and existing entry override behavior |
| Regenerate | Use the edited seed, even if unchanged | Launch once and grow the tank from its configured initial age |
| New random seed | Generate one valid seed before committing | Launch once with that exact seed, even when Random seed on entry is enabled |
| Cancel | Discard this draft | Return to the menu without launching or changing the previous selection |

Back inside a text editor, list or artwork viewer retains its existing navigation behavior. These two buttons appear only in the selector. A running tank continues to use [OnPropertiesChanged](../../wfsource/source/game/plantedtanksettings.cc) for ordinary edits. A speed change must preserve plant age.

## Existing behavior and prerequisite

Start after the [RP01 fixture migration](../investigations/2026-12-31-rp01-cleanup.md#migration-order) and the cleanup of callback routing. Confirm that the selector and Runtime Diagnostics can opt into callbacks independently of OAD storage. Verify the actual interfaces after that work lands. Keep the cleanup and this feature in separate commits.

* [The preview builder](../../engine/planted_preview.cpp#L36) currently builds a real OAD object, clears its storage flag and appends an Actions heading and two rows numbered 100 and 101. [The plant consumer](../../wfsource/source/game/plant_settings.h#L70) currently recognizes the action names and updates the seed, water type and pending launch.
* [The shared host](../../engine/runtime_property_host.cpp#L68) already supports preparation before commit and notification afterward. [The menu](../../wfsource/source/game/game.cc#L1145) consumes the selector’s pending launch. Keep that handoff. A selector has no running actor or level interpreter to call.
* [Keyboard and remote](../../engine/runtime_property_form.cpp#L91), [desktop pointer](../../wfsource/source/game/runtime_property_ui.cc#L55), [touch](../../wfsource/source/game/runtime_property_touch.cc#L319) and [phone](../../wfsource/source/hal/phonepad/controller.html#L258) already understand action rows. Reuse the existing presentation and phone command.

## 1. Compile a button with no stored value

| Layer | Proposed change | Check |
|---|---|---|
| OAS and OAD | Define `TYPEENTRYACTION(key,label,scope,help)` in [types3ds.s](../../wfsource/source/oas/types3ds.s). Add a dedicated `BUTTON_ACTION` in [oad.h](../../wfsource/source/oas/oad.h) and the [Rust reader](../../wftools/wf_oad/src/lib.rs). Reserve the next unused button code after checking all readers. | Round-trip the name, display name, help and scope in one standard descriptor entry. |
| Storage and authoring | Use the entry’s existing string slot for the scope token, either `SELECTOR` or `ACTOR`. Give the entry zero payload width. Teach schema, class header, IFF, XML, dump, Blender and decompiler paths to recognize it. Header and value exporters emit no member, default, property or override for it. | Compile a schema with an action between two numeric fields. Compare offsets, class size, common data and authored values with a control build. Only the descriptor and subsequent descriptor indices may change. |
| Runtime metadata | Normalize to `FieldKind::Action` in [wf_attr_schema](../../wftools/wf_attr_schema/src/lib.rs). Emit form kind 9 in [wf_attr_edit](../../wftools/wf_attr_edit/src/lib.rs#L109). Carry scope explicitly across the [C boundary](../../engine/oad_field_location.h#L28) and its Rust mirror. | Handle actions before [the adapter skips kinds 8 and above](../../engine/runtime_oad_adapter.cpp#L121). No storage lookup, draft value, launch override or settings-provider write. |
| Level compiler | Extend [editable type selection](../../wftools/levcomp-rs/src/editable.rs#L61) to include types with an actor action even if all stored fields are read-only. Keep selector-only types out of the live picker unless another field qualifies them. | Compare action-only, selector-only, mixed and ordinary levels. Test the full OAD and the trimmed descriptor. |

Require a nonempty, unique key within a type. Reject collisions with stored keys, duplicate actions, reserved commands such as `apply` and `cancel`, unknown scopes, overlong names and actions outside a property sheet. Fail with the type and key. Append the plant sheet last so existing field IDs stay stable.

The OAD button code and runtime form kind are separate namespaces. Use the original descriptor index for the form ID, computed as the trimmed prefix count plus the local index. Route behavior by key. Remove literal 100 and 101 from callers and tests. Rebuild the embedded preview, affected levels, generated headers, tools and player together. No aliases or parallel action catalog.

## 2. Bind behavior to the selected instance

Give the host a binding for the current registry, owner, generation, scope and action key. Resolve it when building the form and again before dispatch. An object class registers native handlers when its instance becomes editable. The selector registers handlers on its preview instance. A class name alone cannot distinguish them. Release bindings when the owner disappears, the registry changes or the level unloads.

Use two operations. **Prepare** can reject a press or change a temporary copy of the draft. **After commit** performs the requested effect once. Keep normal field-change notification and the existing Runtime Diagnostics transaction independent.

| Phase | Required behavior |
|---|---|
| Open | Filter out rows from the wrong scope and remove empty headings in both the form and phone snapshot. Report missing handlers during development and omit unavailable buttons. An owner with no usable controls must not appear in the picker. |
| Press | Resolve the current session and owner generation. Verify the ID is a visible, enabled action on this form. Send all input paths through this check. Reject stale sessions, replayed commands, direct writes to an action ID and attempts to invoke another owner’s action. |
| Prepare | Check revision, read-only fields and backing values. Work on a copy. For New random seed call the existing seed generator once, resolve Seed by key and stage a value in the range 0 through 2147483647. Validate the resulting draft. |
| Commit | Use the existing atomic backing write. On failure leave the editable draft and form open, display the reason, and discard the prepared effect. No launch, event or regeneration. Do not run actions on live slider previews or rollback. |
| Dispatch | Invalidate the successful session before any callback can reopen it. Use a committed snapshot and recheck the target lifetime. Dispatch even if the draft was unchanged. Let one handler own each side effect so the field-change hook cannot also regenerate the same tank. |

**Selector implementation.** Move only button creation into OAS. Keep the plant-specific logic in [plant_settings.h](../../wfsource/source/game/plant_settings.h#L70). Both actions stage the selected parameters and set the existing explicit seed and pending launch once. When the selector closes, the [entry editor](../../wfsource/source/game/plant_settings.h#L103) consumes the flag. The normal level entry regenerates the plants. Preserve preview synchronization on open, including the absence of any launch on failed validation.

**Actor implementation.** Prove the generic route with a test actor offering `reset-counter` in `ACTOR` scope. Place two instances in one level. Pressing Reset on one must reach that instance alone, including when no field changed. Bind the handler in the class’s native code. The shared host must have no checks for tank names or specific action keys.

## 3. Add a script receiver after the native path passes

Use a local mailbox on a script-running actor as the first script interface. This is a proposed extension. The selector stays native. [PlantedTankSettings cannot update](../../wfsource/source/game/plantedtanksettings.cc#L43), so it is unsuitable for the script demonstration.

1. Add a separate OAS declaration, `TYPEENTRYMAILBOXACTION(key,label,localSlot,help)`, that emits the same action kind in actor scope with a local mailbox destination. Resolve a named local slot during compilation. Reject system, global, absent, shared or out-of-range destinations. Require exactly one receiver per action.
2. Reserve an actor-local pending flag for each action. On the game thread check that the receiver is live and the slot is clear before committing. Set it to one after success through [the actor mailbox API](../../wfsource/source/game/actor.cc#L1997). Keep the button unavailable until the receiving script clears the slot. Reject a second press while pending so requests cannot silently merge.
3. The existing actor script reads and clears the flag on its next update, then performs the action using the committed settings. Never invoke an interpreter synchronously from a UI callback. Clear any pending delivery on teardown and verify that a replacement actor cannot inherit it.

Demonstrate the same reset behavior with a native receiver and a script receiver on separate test actors. A paused simulation should receive the script action once updates resume. Missing receivers and busy slots must leave the draft untouched. If current mailbox ownership cannot be verified at build time, retain the native feature and bring the script binding design back for review.

## Implementation and acceptance

| Commit | Evidence required before proceeding |
|---|---|
| 1 · Descriptor and tools | Rust compiler and schema tests, malformed input checks, normalized catalog output, header and actor payload comparison. Rebuild Planted Tank and an unrelated level. |
| 2 · Binding and forms | Native host tests for two owners, actor replacement, session replay, unchanged drafts, failed writes, hidden scopes, empty sheets and action-only owners. Check that ordinary Apply, Back, Cancel and diagnostics still work. |
| 3 · Selector migration | Remove manual action rows. Verify both buttons from the compiled OAD in [preview](../../tests/planted_preview_test.cpp), [plant runtime](../../tests/plant_runtime_harness.cc) and [phone](../../tests/test_plant_phone.py) tests. Exercise an explicit seed, random entry, invalid draft, repeated presses and stale phone commands. Count launches and regenerations. |
| 4 · Native actor example | Demonstrate per-instance reset and reload. Verify no action is serialized as a value or exposed through Android settings capabilities. |
| 5 · Device acceptance | Verify desktop pointer and keyboard, touch and phone reconnect. Use the coordinator for cast2 with Chromium 91, held and released directional input, held OK and Back. Record the action, committed seed and launch count. Verify exactly one launch per accepted selector action. |
| 6 · Optional script receiver | After separate approval, test the native and script examples together. Include busy slots, pause and resume, actor replacement, reload and the same input checks on cast2. |

**Approval boundary.** This plan authorizes no implementation. Before engine edits, confirm the OAD type and schema changes, Rust/C interface, adapter and host routing, form filtering, plant preview migration and actor dispatch with Will. Treat the mailbox extension as a separate decision after the native proof. The baseline for comparison is the completed RP01 cleanup.
