//! levcomp — compile a `.lev.bin` (binary IFF) into a flat `.lvl` level file,
//! or decompile a compiled LVAS `.iff` back to a `.lev` text IFF.
//!
//! Rust port of `wftools/iff2lvl`.  MVP scope: objects only (type + position +
//! rotation + bounding box).  OAD data, paths, channels, rooms, and the common
//! block are not yet populated — they appear as empty sections so `lvldump-rs`
//! can still parse the output.
//!
//! Usage (compile):
//!   levcomp <input.lev.bin> <objects.lc> <output.lvl> [<oad_dir>] [--mesh-dir <dir>]
//!
//! Usage (decompile):
//!   levcomp decompile <input.iff> <objects.lc> [--oad-dir <dir>] [-o <output.lev>]
//!                       [--list | --level <tag|index>]
//!   (--list dumps a multi-level cd.iff TOC; --level picks one level to decompile)

mod asset_registry;
mod common_block;
mod decompile;
mod default_holder;
mod editable;
mod lc_parser;
mod lev_parser;
mod ini_writer;
mod lvas_writer;
mod lvl_writer;
mod mesh_bbox;
mod oad_loader;
mod rooms;
#[cfg(test)]
mod test_support;

use std::path::Path;
use std::process;

const VERSION: &str = env!("CARGO_PKG_VERSION");

fn usage() -> ! {
    eprintln!("Usage: levcomp <input.lev.bin> <objects.lc> <output.lvl> [<oad_dir>] [--mesh-dir <dir>] [--share-models] [--iff-txt <path>] [--no-default-settings] [--textile-ini <path>]");
    eprintln!("       levcomp decompile <input.iff> <objects.lc> [--oad-dir <dir>] [-o <output.lev>] [--list | --level <tag|index>]");
    eprintln!();
    eprintln!("  oad_dir:        directory of compiled <class>.oad files (optional).");
    eprintln!("                  When present, each object's OAD data block is sized");
    eprintln!("                  from its class schema; when absent, OADSize = 0.");
    eprintln!("  --no-default-settings: do not append a default LevelSettings holder to a level that");
    eprintln!("                  has none (default: appended when oad_dir holds global_settings.inc,");
    eprintln!("                  so every level offers the global settings such as Show framerate).");
    eprintln!("  --share-models: pack byte-identical MODL files once per asset slot.");
    eprintln!("  --mesh-dir:     directory containing mesh .iff files (optional).");
    eprintln!("  --mesh-ref-prefix: path prefix prepended to mesh file-include refs in the");
    eprintln!("                  .iff.txt (e.g. \"../smb/\" for a shared mesh dir; default none).");
    eprintln!("                  When present, each object's bbox is extended to");
    eprintln!("                  encompass its mesh vertices.  Also writes asset.inc");
    eprintln!("                  alongside the output .lvl for the iff.prp pipeline.");
    eprintln!("  --iff-txt:      also emit a LVAS text-IFF that subsumes the prep step's");
    eprintln!("                  iff.prp expansion.  Compile via iffcomp-rs to produce");
    eprintln!("                  the final <level>.iff.");
    eprintln!("  --textile-ini:  also emit textile's input INI (subsumes prep's ini.prp");
    eprintln!("                  expansion).  Matches the [Version] + [Rooms] shape the");
    eprintln!("                  original pipeline produced.");
    process::exit(1);
}

fn run_decompile(args: &[String]) {
    // args[0] = "decompile", args[1..] = remaining
    if args.len() < 3 {
        eprintln!("Usage: levcomp decompile <input.iff> <objects.lc> [--oad-dir <dir>] [-o <output.lev>] [--list | --level <tag|index>]");
        process::exit(1);
    }
    let iff_path = Path::new(&args[1]);
    let lc_path  = Path::new(&args[2]);

    let mut oad_dir_str: Option<String> = None;
    let mut out_str: Option<String> = None;
    let mut level_sel: Option<String> = None;
    let mut list_toc = false;

    let mut i = 3;
    while i < args.len() {
        match args[i].as_str() {
            "--oad-dir" => {
                i += 1;
                if i >= args.len() {
                    eprintln!("error: --oad-dir requires a directory argument");
                    process::exit(1);
                }
                oad_dir_str = Some(args[i].clone());
            }
            "-o" => {
                i += 1;
                if i >= args.len() {
                    eprintln!("error: -o requires a file argument");
                    process::exit(1);
                }
                out_str = Some(args[i].clone());
            }
            // Multi-level GAME archive (cd.iff): pick a level by FOURCC tag (L4)
            // or decimal TOC index (0=SHEL, 1=L0, …).
            "--level" => {
                i += 1;
                if i >= args.len() {
                    eprintln!("error: --level requires a tag or index argument");
                    process::exit(1);
                }
                level_sel = Some(args[i].clone());
            }
            // Dump the GAME archive's TOC (tag/offset/size) and exit.
            "--list" => {
                list_toc = true;
            }
            other => {
                eprintln!("error: unexpected argument: {}", other);
                process::exit(1);
            }
        }
        i += 1;
    }

    // Default output: replace .iff extension with .lev, or add .lev
    let out_path_buf = if let Some(s) = out_str {
        std::path::PathBuf::from(s)
    } else {
        iff_path.with_extension("lev")
    };
    let out_path = out_path_buf.as_path();
    let oad_dir = oad_dir_str.as_deref().map(Path::new);

    eprintln!("levcomp v{VERSION} decompile");
    eprintln!("  input : {}", iff_path.display());
    eprintln!("  .lc   : {}", lc_path.display());
    eprintln!("  output: {}", out_path.display());
    if let Some(d) = oad_dir { eprintln!("  oad   : {}", d.display()); }

    decompile::run(iff_path, lc_path, oad_dir, out_path, level_sel.as_deref(), list_toc)
        .unwrap_or_else(|e| {
            eprintln!("error: {}", e);
            process::exit(1);
        });
}

fn main() {
    let args: Vec<String> = std::env::args().collect();

    // Dispatch on first argument being "decompile"
    if args.get(1).map(|s| s.as_str()) == Some("decompile") {
        run_decompile(&args[1..]);
        return;
    }

    if args.len() < 4 { usage(); }

    let lev_path = Path::new(&args[1]);
    let lc_path  = Path::new(&args[2]);
    let out_path = Path::new(&args[3]);

    // Parse remaining args: positional oad_dir + named --mesh-dir / --iff-txt.
    let mut oad_dir_str: Option<String> = None;
    let mut mesh_dir_str: Option<String> = None;
    let mut iff_txt_str: Option<String> = None;
    let mut textile_ini_str: Option<String> = None;
    let mut share_models = false;
    let mut no_default_settings = false;
    let mut mesh_ref_prefix = String::new();
    {
        let mut i = 4;
        while i < args.len() {
            if args[i] == "--mesh-dir" {
                i += 1;
                if i >= args.len() { usage(); }
                mesh_dir_str = Some(args[i].clone());
            } else if args[i] == "--mesh-ref-prefix" {
                i += 1;
                if i >= args.len() { usage(); }
                mesh_ref_prefix = args[i].clone();
            } else if args[i] == "--iff-txt" {
                i += 1;
                if i >= args.len() { usage(); }
                iff_txt_str = Some(args[i].clone());
            } else if args[i] == "--share-models" {
                share_models = true;
            } else if args[i] == "--no-default-settings" {
                no_default_settings = true;
            } else if args[i] == "--textile-ini" {
                i += 1;
                if i >= args.len() { usage(); }
                textile_ini_str = Some(args[i].clone());
            } else if oad_dir_str.is_none() && !args[i].starts_with("--") {
                oad_dir_str = Some(args[i].clone());
            } else {
                eprintln!("error: unexpected argument: {}", args[i]);
                usage();
            }
            i += 1;
        }
    }
    let oad_dir  = oad_dir_str.as_deref().map(Path::new);

    let mesh_dir = mesh_dir_str.as_deref().map(Path::new);

    eprintln!("levcomp v{VERSION}");
    eprintln!("  input : {}", lev_path.display());
    eprintln!("  .lc   : {}", lc_path.display());
    eprintln!("  output: {}", out_path.display());
    if let Some(d) = oad_dir  { eprintln!("  oad   : {}", d.display()); }
    if let Some(d) = mesh_dir { eprintln!("  meshes: {}", d.display()); }

    let lev_data = std::fs::read(lev_path).unwrap_or_else(|e| {
        eprintln!("error: cannot read {}: {}", lev_path.display(), e);
        process::exit(1);
    });

    let mut objects = lev_parser::parse(&lev_data).unwrap_or_else(|e| {
        eprintln!("error: parsing {}: {}", lev_path.display(), e);
        process::exit(1);
    });
    eprintln!("  parsed {} objects", objects.len());

    let classes = lc_parser::load(lc_path).unwrap_or_else(|e| {
        eprintln!("error: {}", e);
        process::exit(1);
    });
    eprintln!("  loaded {} classes", classes.names.len());

    let schemas = if let Some(d) = oad_dir {
        let mut needed: std::collections::HashSet<String> = objects.iter()
            .map(|obj| obj.class_name.to_lowercase()).collect();
        // The default holder can be appended after the export is parsed;
        // Actor and LevelObj support editable settings descriptors.
        needed.extend(["actor", "levelobj", "levelsettings"].iter().map(|s| s.to_string()));
        let s = oad_loader::OadSchemas::load_selected(d, &needed)
        .unwrap_or_else(|e| {
            eprintln!("error: {}", e);
            process::exit(1);
        });
        eprintln!("  loaded OAD schemas");
        s
    } else {
        oad_loader::OadSchemas::empty()
    };

    // A level with no settings holder gets a default one, so every level offers the global settings
    // (oas/global_settings.inc, today Show framerate). Needs the OAD directory, which holds that file.
    if !no_default_settings {
        if let Some(d) = oad_dir {
            if let Ok(text) = std::fs::read_to_string(d.join("global_settings.inc")) {
                let keys = default_holder::global_keys(&text);
                let has_key = |class: &str, key: &str| {
                    schemas.get(class).map_or(false, |oad| {
                        oad.entries.iter().any(|e| {
                            let end = e.name.iter().position(|&b| b == 0).unwrap_or(e.name.len());
                            &e.name[..end] == key.as_bytes()
                        })
                    })
                };
                match default_holder::ensure(&mut objects, &keys, &|c| classes.index_of(c).is_some(), &has_key) {
                    Ok(default_holder::Outcome::Added) => eprintln!(
                        "  no settings holder: added a default '{}' ({}) so the level offers {}",
                        "Level Settings", default_holder::HOLDER_CLASS, keys.join(", ")),
                    Ok(default_holder::Outcome::Skipped(why)) => eprintln!("  default settings holder skipped: {why}"),
                    Ok(default_holder::Outcome::AlreadyHas) => {}
                    Err(e) => { eprintln!("error: default settings holder: {e}"); process::exit(1); }
                }
            }
        }
    }

    // Warn if no Ambient-type Light actor authored. With Camera::SetAmbientColor
    // defaulting to Color::black (wfsource/source/game/level.cc:1158) and the
    // shader having no implicit ambient term (backend_modern.cc:84), the
    // shadowed side of any curved-geometry actor renders pure black. See
    // docs/level-design-troubleshooting.md "Actor renders pure black despite
    // light" + docs/plans/2026-06-01-ambient-light-default-and-warnings.md.
    {
        let mut total_lights = 0usize;
        let mut ambient_lights = 0usize;
        let mut str_data_mismatch: Vec<String> = Vec::new();
        for obj in objects.iter() {
            if !obj.class_name.eq_ignore_ascii_case("light") { continue; }
            total_lights += 1;
            // lightType is I32 enum: DATA 0=Directional, 1=Ambient. STR is the
            // human-readable label, which can disagree with DATA — that's a
            // separate authoring bug worth flagging (mm_practice shipped with it).
            let Some(field) = obj.find_field("lightType") else { continue; };
            let data_bytes = lev_parser::field_data(field);
            let mut data_value = 0i32;
            if data_bytes.len() >= 4 {
                data_value = i32::from_le_bytes([data_bytes[0], data_bytes[1],
                                                  data_bytes[2], data_bytes[3]]);
            }
            let str_value = lev_parser::field_str_child_only(field);
            if data_value == 1 { ambient_lights += 1; }
            let str_says_ambient = str_value.eq_ignore_ascii_case("Ambient");
            let str_says_directional = str_value.eq_ignore_ascii_case("Directional");
            let data_says_ambient = data_value == 1;
            let data_says_directional = data_value == 0;
            if (str_says_ambient && data_says_directional) ||
               (str_says_directional && data_says_ambient) {
                str_data_mismatch.push(obj.name.clone());
            }
        }
        if total_lights > 0 && ambient_lights == 0 {
            eprintln!(
                "levcomp-rs: WARNING: level has {} Light actor(s) but none are \
                 lightType=Ambient — Camera::SetAmbientColor defaults to black, so \
                 any curved-geometry actor (sphere, terrain, lander hull) will \
                 render pure black on its shadowed side. Add an Ambient Light \
                 (wf_lightType='Ambient', RGB ~0.4 grey). See \
                 docs/level-design-troubleshooting.md \"Actor renders pure black \
                 despite light\".",
                total_lights
            );
        }
        for name in &str_data_mismatch {
            eprintln!(
                "levcomp-rs: WARNING: Light actor {:?} has lightType DATA / STR \
                 mismatch (one says Directional, the other says Ambient). Runtime \
                 reads DATA, so the STR label is misleading. Fix the source data.",
                name
            );
        }
    }

    // Pre-compute mesh bboxes per object (None when no mesh dir or no Mesh Name).
    let mesh_bboxes: Vec<Option<[i32; 6]>> = objects.iter().map(|obj| {
        let mdir = mesh_dir?;
        let name = obj.find_field("Mesh Name")
            .map(crate::lev_parser::field_str_value)?;
        if name.is_empty() { return None; }
        let path = mesh_bbox::find_case_insensitive(mdir, &name)?;
        let bbox = mesh_bbox::load(&path)?;
        eprintln!("  mesh bbox for {}: {:?}", name, bbox);
        Some(bbox)
    }).collect();

    // Build asset registry — populated during OAD serialization inside write().
    let mut assets = asset_registry::AssetRegistry::new();

    if share_models {
        assets.share_models_in(mesh_dir.unwrap_or_else(|| Path::new(".")));
    }

    let mut plan = lvl_writer::LevelPlan {
        objects: &objects,
        classes: &classes,
        schemas: &schemas,
        mesh_bboxes: &mesh_bboxes,
        assets: &mut assets,
    };
    let bytes = lvl_writer::write(&mut plan).unwrap_or_else(|e| {
        eprintln!("error: writing level: {}", e);
        process::exit(1);
    });

    std::fs::write(out_path, &bytes).unwrap_or_else(|e| {
        eprintln!("error: writing {}: {}", out_path.display(), e);
        process::exit(1);
    });
    eprintln!("  wrote {} bytes", bytes.len());

    // Write asset.inc alongside the .lvl when mesh assets were registered.
    let level_name = out_path
        .file_stem()
        .and_then(|s| s.to_str())
        .unwrap_or("level")
        .to_string();
    if !assets.is_empty() {
        let asset_inc_path = out_path.with_file_name("asset.inc");
        let text = assets.asset_inc(&level_name);
        std::fs::write(&asset_inc_path, text).unwrap_or_else(|e| {
            eprintln!("warning: could not write {}: {}", asset_inc_path.display(), e);
        });
        eprintln!("  wrote {}", asset_inc_path.display());
    }

    // Emit the LVAS text-IFF when --iff-txt was given. Subsumes prep.
    if let Some(iff_txt) = iff_txt_str.as_deref() {
        let iff_txt_path = Path::new(iff_txt);
        // Collect the distinct, sorted list of room indices that own
        // mesh assets (all registered non-PERM entries). Texture rooms
        // that carry no meshes — e.g. `RM0` in snowgoons — still need
        // their own ASS-slot chunk in the LVAS, so callers can widen
        // this set as more of the texture pipeline lands. For now we
        // include any room that appears in the registry plus a fixed
        // RM0 slot when the level has at least one per-room bucket
        // (matches snowgoons; other levels may need different handling
        // once textile-rs is wired up).
        use std::collections::BTreeSet;
        let mut room_set: BTreeSet<i32> = BTreeSet::new();
        for (_, id) in assets.entries() {
            let room = ((*id as u32) >> 12) & 0xFFF;
            if room != 0xFFF {
                room_set.insert(room as i32);
            }
        }
        // Snowgoons has RM0 (textures only) + RM1 (meshes + textures).
        // The registry only surfaces RM1; add RM0 explicitly so the TOC
        // and chunk list match the oracle.
        if !room_set.is_empty() {
            room_set.insert(0);
        }
        let rooms: Vec<i32> = room_set.into_iter().collect();
        lvas_writer::write(&assets, &level_name, &rooms, iff_txt_path, &mesh_ref_prefix)
            .unwrap_or_else(|e| {
                eprintln!("warning: could not write {}: {}", iff_txt_path.display(), e);
            });
        eprintln!("  wrote {}", iff_txt_path.display());
    }

    // Emit textile's input INI when --textile-ini was given. Subsumes prep's
    // ini.prp expansion (wfsource/levels.src/ini.prp).
    if let Some(textile_ini) = textile_ini_str.as_deref() {
        let textile_ini_path = Path::new(textile_ini);
        ini_writer::write(&assets, &level_name, textile_ini_path, mesh_dir_str.as_deref().unwrap_or("."))
            .unwrap_or_else(|e| {
                eprintln!("warning: could not write {}: {}", textile_ini_path.display(), e);
            });
        eprintln!("  wrote {}", textile_ini_path.display());
    }
}
