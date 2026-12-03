//! Load `.oad` schema files and compute the per-object OAD data block size
//! for each class.
//!
//! Per-object OAD layout (matches `wftools/iff2lvl/oad.cc` + `lvldump-rs/src/oad.rs`):
//!
//! ```text
//! For each OAD entry in schema order:
//!   CommonBlock     → write 4-byte offset into common data; next fields read
//!                     from common data, not per-object
//!   EndCommon       → back to per-object data
//!   inside common   → 0 bytes here (stored in common data)
//!   outside common  → `field_size(entry)` bytes, per ButtonType
//! ```

use std::path::Path;
use wf_oad::{ButtonType, OadEntry, OadFile};

use std::collections::{HashMap, HashSet};

use crate::asset_registry::AssetRegistry;
use crate::common_block::CommonBlockBuilder;
use crate::lev_parser::{field_data, field_str_child_only, field_str_value, LevObject};

#[cfg(test)]
mod load_tests {
    use super::*;

    #[test]
    fn selected_load_ignores_unrelated_but_rejects_used_invalid_schema() {
        let unique = std::time::SystemTime::now().duration_since(std::time::UNIX_EPOCH).unwrap().as_nanos();
        let dir = std::env::temp_dir().join(format!("levcomp-selected-{}-{unique}", std::process::id()));
        std::fs::create_dir_all(&dir).unwrap();
        std::fs::write(dir.join("unrelated.oad"), b"invalid").unwrap();
        let selected = HashSet::from(["player".to_string()]);
        assert!(OadSchemas::load_selected(&dir, &selected).is_ok());
        assert!(OadSchemas::load_dir(&dir).is_err());
        std::fs::write(dir.join("player.oad"), b"invalid").unwrap();
        assert!(OadSchemas::load_selected(&dir, &selected).is_err());
        std::fs::remove_dir_all(dir).unwrap();
    }
}

/// Per-class schema bundle — maps a class name to its parsed `.oad` file.
pub struct OadSchemas {
    by_class: std::collections::HashMap<String, OadFile>,
}

impl OadSchemas {
    pub fn empty() -> Self {
        Self { by_class: std::collections::HashMap::new() }
    }

    /// Load every `<class>.oad` file found in `dir`.  Class name is the file
    /// stem, lowercased, to match how objects.lc records class identity.
    pub fn load_dir(dir: &Path) -> Result<Self, String> {
        Self::load_filtered(dir, None)
    }

    /// Compile only needs descriptors for exported classes and the shared
    /// settings machinery. Decompilation continues to load the whole roster.
    pub fn load_selected(dir: &Path, classes: &HashSet<String>) -> Result<Self, String> {
        Self::load_filtered(dir, Some(classes))
    }

    fn load_filtered(dir: &Path, selected: Option<&HashSet<String>>) -> Result<Self, String> {
        let mut by_class = std::collections::HashMap::new();
        for entry in std::fs::read_dir(dir).map_err(|e| format!("read_dir {}: {e}", dir.display()))? {
            let entry = entry.map_err(|e| e.to_string())?;
            let path = entry.path();
            if path.extension().and_then(|s| s.to_str()) != Some("oad") {
                continue;
            }
            let stem = path
                .file_stem()
                .and_then(|s| s.to_str())
                .map(|s| s.to_lowercase())
                .unwrap_or_default();
            if stem.is_empty() || stem == "common" {
                continue;  // skip common.oad — handled separately for common block fields
            }
            if selected.is_some_and(|classes| !classes.contains(&stem)) {
                continue;
            }
            let bytes = std::fs::read(&path).map_err(|e| format!("read {}: {e}", path.display()))?;
            let oad = OadFile::read(&mut std::io::Cursor::new(&bytes))
                .map_err(|e| format!("parse {}: {e}", path.display()))?;
            by_class.insert(stem, oad);
        }
        Ok(Self { by_class })
    }

    pub fn get(&self, class: &str) -> Option<&OadFile> {
        self.by_class.get(&class.to_lowercase())
    }

    #[cfg(test)]
    pub fn insert(&mut self, class: &str, oad: OadFile) {
        self.by_class.insert(class.to_lowercase(), oad);
    }
}

pub use wf_oad::field_size;

/// Compute the per-object OAD data size for a class: sum of field sizes for
/// every entry that lives *outside* a COMMONBLOCK (including the COMMONBLOCK
/// marker itself, which contributes a 4-byte offset into the common block).
pub fn per_object_size(schema: &OadFile) -> usize {
    let mut size = 0;
    let mut in_common = false;
    for entry in &schema.entries {
        match entry.button_type {
            ButtonType::CommonBlock => {
                // Marker itself always writes its 4-byte offset.
                size += 4;
                in_common = true;
            }
            ButtonType::EndCommon => {
                in_common = false;
            }
            _ => {
                if !in_common {
                    size += field_size(entry);
                }
            }
        }
    }
    size
}

// ── Pass 1: precompute XDATA common-block offsets ────────────────────────────

/// Side table of precomputed XDATA offsets, keyed by `(obj_idx, entry_idx)`.
///
/// `obj_idx` is the caller's `plan.objects` index (0-based; the NULL_Object
/// sentinel at slot 0 isn't a real OAD-bearing object, so callers index from
/// their real objects vector).  `entry_idx` is the schema-entry position
/// within that object's class OAD.
///
/// Only XDATA entries with action ∈ {COPY, SCRIPT, OBJECTLIST,
/// CONTEXTUALANIMATIONLIST} populate this table; other entries are absent
/// (not inserted). Pass 2 reads an `Option<i32>` and falls back to the
/// schema-default or sentinel value when missing — mirroring iff2lvl's
/// behavior where `td->SetDef` is skipped for XDATA paths that don't call
/// `AddCommonBlockData` (e.g. `XDATA_CONTEXTUALANIMATIONLIST` with no
/// AppData available).
pub type XDataOffsets = HashMap<(usize, usize), i32>;

/// Pass 1 — iterate all objects × all OAD entries, and for each XDATA entry
/// with action 1..=4 call `common.add(...)` and record the returned offset.
///
/// Mirrors `wftools/iff2lvl/level4.cc::AddXDataToCommonData`, which runs
/// **before** `CreateCommonData` so that Phase-2 common-block sections can
/// dedup against XDATA script bytes that got added first. The dedup in
/// `CommonBlockBuilder::add` is greedy — earlier runs of bytes win — so
/// emission order determines sharing, which determines total common-area
/// size. See `docs/plans/2026-04-19-levcomp-common-block-two-phase.md`.
///
/// Callers must invoke this before the per-object `serialize_oad_data` loop,
/// so the `common` area already holds all XDATA bytes by the time
/// COMMONBLOCK-enclosed sections are added.
pub fn precompute_xdata_offsets(
    objects: &[LevObject],
    schemas: &OadSchemas,
    common: &mut CommonBlockBuilder,
) -> XDataOffsets {
    let mut table: XDataOffsets = HashMap::new();
    for (obj_idx, obj) in objects.iter().enumerate() {
        let Some(schema) = schemas.get(&obj.class_name) else {
            continue;
        };
        for (entry_idx, entry) in schema.entries.iter().enumerate() {
            if entry.button_type != ButtonType::XData {
                continue;
            }
            let action = entry.xdata_conversion_action();
            if !(1..=4).contains(&action) {
                continue;
            }
            // levcomp computes the Level Object's runtime-editing fields after
            // pass 2 (editable.rs); pass 2 writes -1 for them meanwhile.
            if crate::editable::is_synthesized(&obj.class_name, entry.name_str()) {
                continue;
            }
            let text = obj
                .find_field(entry.name_str())
                .map(field_str_value)
                .unwrap_or_default();
            // Match iff2lvl's `AddXDataToCommonData` action dispatch:
            //
            //   OBJECTLIST (2) — always emit a block even for empty list;
            //     an empty list is just the single 0xFFFFFFFF terminator
            //     (iff2lvl appends the terminator after the list then
            //     `AddCommonBlockData`s the whole thing). Non-empty lists
            //     aren't yet exercised by our test levels; when they are,
            //     this path needs the object-name → index resolution that
            //     iff2lvl does at level4.cc ~566ff.
            //
            //   COPY (1) / SCRIPT (4) — NUL-terminate the script text and
            //     pad to 4-byte alignment, then `AddCommonBlockData`.
            //     Empty-script path: iff2lvl skips `SetDef`, which our
            //     Pass 2 mirrors by leaving the table entry absent and
            //     writing -1 as the per-object OAD byte.
            //
            //   CONTEXTUALANIMATIONLIST (3) — iff2lvl hard-codes
            //     `xdataSize = -1; // Waiting for AppData`, so this path
            //     never calls `AddCommonBlockData` in practice; we match
            //     by leaving the table entry absent.
            let offset: Option<i32> = match action {
                2 if text.is_empty() => {
                    Some(common.add(&0xffffffffu32.to_le_bytes()))
                }
                2 => {
                    // Non-empty OBJECTLIST: not yet exercised; safe
                    // fallback is the single-terminator block. When a
                    // real test level exercises this, port iff2lvl's
                    // level4.cc OBJECTLIST parsing here.
                    Some(common.add(&0xffffffffu32.to_le_bytes()))
                }
                1 | 4 if !text.is_empty() => {
                    let mut bytes = text.into_bytes();
                    bytes.push(0);
                    while bytes.len() % 4 != 0 { bytes.push(0); }
                    Some(common.add(&bytes))
                }
                _ => None, // empty COPY/SCRIPT, all CONTEXTUALANIMATIONLIST
            };
            if let Some(off) = offset {
                table.insert((obj_idx, entry_idx), off);
            }
        }
    }
    table
}

// ── Pass 2: per-object OAD payload serialization ─────────────────────────────

/// Emit the binary OAD data block for one object.
///
/// Pass 2 of the two-phase common-block emission. Walks the class schema in
/// order; for any XDATA entry the 4-byte value comes from the `xdata_offsets`
/// side table populated by [`precompute_xdata_offsets`] in Pass 1 — not from
/// a fresh `common.add(...)` call. COMMONBLOCK…ENDCOMMON sections accumulate
/// their 4-byte per-entry values (including Pass-1 XDATA offsets read from
/// the side table) into a temp buffer, which gets `common.add`ed on close.
///
/// `obj_idx` must match the key used during Pass 1 (caller's
/// `plan.objects[obj_idx]` == `obj`).
pub fn serialize_oad_data(
    schema: &OadFile,
    obj: &LevObject,
    obj_idx: usize,
    common: &mut CommonBlockBuilder,
    xdata_offsets: &XDataOffsets,
    name_to_idx: &HashMap<String, i32>,
    assets: &mut AssetRegistry,
    asset_room: i32,
) -> Vec<u8> {
    let mut out = Vec::new();
    let mut i = 0;
    while i < schema.entries.len() {
        let entry = &schema.entries[i];
        match entry.button_type {
            ButtonType::CommonBlock => {
                let mut section = Vec::new();
                let mut j = i + 1;
                while j < schema.entries.len()
                    && schema.entries[j].button_type != ButtonType::EndCommon
                {
                    let e = &schema.entries[j];
                    serialize_entry(
                        &mut section, e, obj, obj_idx, j,
                        true, xdata_offsets, name_to_idx, assets, asset_room,
                    );
                    j += 1;
                }
                while section.len() % 4 != 0 { section.push(0); }
                let offset = common.add(&section);
                push_i32(&mut out, offset);
                i = j + 1;
            }
            ButtonType::EndCommon => {
                i += 1;
            }
            _ => {
                serialize_entry(
                    &mut out, entry, obj, obj_idx, i,
                    false, xdata_offsets, name_to_idx, assets, asset_room,
                );
                i += 1;
            }
        }
    }
    out
}

fn serialize_entry(
    out: &mut Vec<u8>,
    entry: &OadEntry,
    obj: &LevObject,
    obj_idx: usize,
    entry_idx: usize,
    in_common: bool,
    xdata_offsets: &XDataOffsets,
    name_to_idx: &HashMap<String, i32>,
    assets: &mut AssetRegistry,
    asset_room: i32,
) {
    let key = entry.name_str();
    let chunk = obj.find_field(key);

    match entry.button_type {
        ButtonType::Fixed32 | ButtonType::Int32 => {
            let value = int_value(entry, chunk, obj);
            push_i32(out, value);
        }
        ButtonType::Fixed16 | ButtonType::Int16 => {
            let value = int_value(entry, chunk, obj) as i16;
            out.extend_from_slice(&value.to_le_bytes());
        }
        ButtonType::Int8 => {
            let value = int_value(entry, chunk, obj) as i8;
            out.push(value as u8);
        }
        ButtonType::String => {
            let text = chunk.map(field_str_value).unwrap_or_default();
            let len = entry.len as usize;
            let bytes = text.as_bytes();
            let copy = bytes.len().min(len);
            out.extend_from_slice(&bytes[..copy]);
            out.extend(std::iter::repeat(0u8).take(len - copy));
        }
        ButtonType::ObjectReference | ButtonType::ClassReference => {
            // iff2lvl / max2lvl resolve ObjectReference by looking up the
            // .lev sub-chunk's nested STR value (the referenced object's
            // name) in the level's object-name table.  When no name is
            // given or it can't be resolved, iff2lvl/oad.cc:1677 uses
            // default 0 outside common blocks; level3.cc:99 uses -1 inside.
            let text = chunk.map(field_str_value).unwrap_or_default();
            let resolved = if !text.is_empty() {
                name_to_idx.get(&text).copied()
            } else {
                None
            };
            let val = resolved.unwrap_or(if in_common { -1 } else { 0 });
            push_i32(out, val);
        }
        ButtonType::MeshName | ButtonType::Filename => {
            // Both BUTTON_MESHNAME and BUTTON_FILENAME are used for the
            // "Mesh Name" field (the fixture OADs use FILENAME=7; newer OAS
            // uses MESHNAME=19).  Either way: if the value is a .iff file,
            // register it in the asset registry.  Other file types (not yet
            // tracked in Phase 2c) write 0.
            let name = chunk.map(field_str_value).unwrap_or_default();
            let id = if name.to_ascii_lowercase().ends_with(".iff") && !name.is_empty() {
                assets.add_iff_room(&name, asset_room)
            } else {
                0
            };
            push_i32(out, id);
        }
        ButtonType::XData => {
            // XData fields (actions 1..=4) materialise as a 4-byte offset
            // into the common data area. The offset was computed in Pass 1
            // (`precompute_xdata_offsets`) before any COMMONBLOCK section
            // was added, so the `common` area already contains every
            // XDATA blob and our Pass-2 COMMONBLOCK additions can dedup
            // against them (matching iff2lvl's emission order).
            //
            // Fallback when Pass 1 didn't populate the table (matching
            // iff2lvl's "no SetDef" cases):
            //   XDATA_COPY (1) / XDATA_SCRIPT (4):  no script text → -1.
            //   XDATA_CONTEXTUALANIMATIONLIST (3):  always -1 until
            //     AppData gets wired up (`xdataSize = -1` hardcoded in
            //     iff2lvl's level4.cc path).
            //   XDATA_OBJECTLIST (2):  always populated in Pass 1
            //     (iff2lvl emits at least the empty-list sentinel block).
            let action = entry.xdata_conversion_action();
            if (1..=4).contains(&action) {
                let value = xdata_offsets
                    .get(&(obj_idx, entry_idx))
                    .copied()
                    .unwrap_or(-1);
                push_i32(out, value);
            }
        }
        _ => {}  // size-0 entries (PropertySheet, GroupStart, GroupStop, flags)
    }
}

/// Resolve an integer-valued field (I32/I16/I8 with or without enum items)
/// from the .lev chunk, falling back to the schema default.
///
/// - If the entry has enum items ("A|B|C") and the .lev chunk carries a nested
///   STR label, return the matching item's index.
/// - Otherwise, if the chunk has a DATA payload, return its value as i32.
/// - Otherwise, return the schema default.
fn int_value(entry: &OadEntry, chunk: Option<&wf_iff::IffChunk>, _obj: &LevObject) -> i32 {
    let Some(chunk) = chunk else {
        return entry.def;
    };

    // Enum-style lookup via STR: iff2lvl applies this when ShowAs is
    // either `SHOW_AS_DROPMENU` or `SHOW_AS_RADIOBUTTONS`
    // (iff2lvl/oad.cc:1245-1276). All other ShowAs values for
    // BUTTON_INT32 — N_A (0), NUMBER (1), SLIDER (2), HIDDEN (6),
    // COLOR (7), CHECKBOX (8) — read DATA directly and ignore any STR
    // sibling. Snowgoons has two witnesses:
    //   - CamShot01/GMACamShot `Rotation`/`Position X/Y/Z` fields have
    //     ShowAs=RADIOBUTTONS, STR="Track"/"Relative", DATA=0 →
    //     iff2lvl picks STR (index 1). `21ca707` fixed this.
    //   - Omni01/Omni02 `lightType` has ShowAs=NUMBER with
    //     contradictory STR="Ambient"+DATA=0 → iff2lvl picks DATA=0.
    //     Without the ShowAs gate here the STR path fired and demoted
    //     both directional lights to ambient, dimming the scene.
    const SHOW_AS_DROPMENU: u8 = 4;
    const SHOW_AS_RADIOBUTTONS: u8 = 5;
    let items = entry.string_str();
    // Compare the presentation without its modifier bits: a radio field
    // declared SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE is 0x45 (R4).
    let show_as = entry.show_as_base();
    let use_str = show_as == SHOW_AS_DROPMENU
        || show_as == SHOW_AS_RADIOBUTTONS;
    if use_str && !items.is_empty() && items.contains('|') {
        let label = field_str_child_only(chunk);
        if !label.is_empty() {
            if let Some(idx) = items.split('|').position(|it| it.trim() == label.trim()) {
                return idx as i32;
            }
        }
    }

    // Numeric: read the DATA payload as a little-endian i32 (or shorter width).
    let data = field_data(chunk);
    if data.len() >= 4 {
        i32::from_le_bytes(data[..4].try_into().unwrap())
    } else if data.len() >= 2 {
        i16::from_le_bytes(data[..2].try_into().unwrap()) as i32
    } else if data.len() == 1 {
        data[0] as i8 as i32
    } else {
        entry.def
    }
}

fn push_i32(out: &mut Vec<u8>, v: i32) {
    out.extend_from_slice(&v.to_le_bytes());
}
