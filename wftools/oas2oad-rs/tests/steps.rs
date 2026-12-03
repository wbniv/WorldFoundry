//! Slider steps (`stepUp=>X, stepDown=>Y`), docs/plans/2026-12-03-slider-up-down-steps.md.
//!
//! oas2oad writes them into union bytes 201..208 of a field's 1491-byte entry
//! (entry bytes 925..932) and refuses steps the TV form cannot use: a negative
//! step, one larger than `max - min`, or one on a field that is not a slider.

use std::path::{Path, PathBuf};
use std::process::{Command, Output};
use std::sync::Once;

fn repo_root() -> PathBuf {
    Path::new(env!("CARGO_MANIFEST_DIR")).ancestors().nth(2).unwrap().to_path_buf()
}

fn oas_dir() -> PathBuf {
    repo_root().join("wfsource/source/oas")
}

fn prep_bin() -> PathBuf {
    repo_root().join("wftools/prep/prep")
}

fn ensure_prep() {
    static BUILD: Once = Once::new();
    BUILD.call_once(|| {
        if prep_bin().exists() {
            return;
        }
        let status = Command::new("bash")
            .arg(repo_root().join("wftools/prep/build.sh"))
            .status()
            .expect("spawn prep build.sh");
        assert!(status.success(), "prep build.sh failed");
    });
}

/// Compile one field line in a throwaway settings object; returns the result and the .oad path.
fn compile(stem: &str, field: &str) -> (Output, PathBuf) {
    ensure_prep();
    let dir = std::env::temp_dir().join(format!("oas2oad-steps-{}-{stem}", std::process::id()));
    std::fs::create_dir_all(&dir).unwrap();
    let oas = dir.join(format!("{stem}.oas"));
    std::fs::write(
        &oas,
        format!("TYPEHEADER(Step Test,StepTest)\nPROPERTY_SHEET_HEADER(Numbers,1)\n{field}\nPROPERTY_SHEET_FOOTER\nTYPEFOOTER\n"),
    )
    .unwrap();
    let out = dir.join(format!("{stem}.oad"));
    let result = Command::new(env!("CARGO_BIN_EXE_oas2oad"))
        .arg(format!("--prep={}", prep_bin().display()))
        .arg(format!("--types={}", oas_dir().join("types3ds.s").display()))
        .arg("-o")
        .arg(&out)
        .arg(&oas)
        .output()
        .expect("run oas2oad");
    (result, out)
}

fn entry_named<'a>(oad: &'a [u8], name: &str) -> &'a [u8] {
    assert_eq!((oad.len() - 80) % 1491, 0, "OAD is not 80 + 1491·n bytes");
    oad[80..]
        .chunks_exact(1491)
        .find(|e| {
            let end = e[1..65].iter().position(|&b| b == 0).unwrap();
            &e[1..1 + end] == name.as_bytes()
        })
        .unwrap_or_else(|| panic!("no entry named {name}"))
}

fn i32_at(entry: &[u8], at: usize) -> i32 {
    i32::from_le_bytes(entry[at..at + 4].try_into().unwrap())
}

fn refused(stem: &str, field: &str, wanted: &str) {
    let (result, out) = compile(stem, field);
    let stderr = String::from_utf8_lossy(&result.stderr);
    assert!(!result.status.success(), "{stem}: oas2oad accepted it");
    assert!(stderr.contains(&format!("{stem}.oas")), "{stem}: no file name in: {stderr}");
    assert!(stderr.contains("field 'Wheels'"), "{stem}: no field name in: {stderr}");
    assert!(stderr.contains(wanted), "{stem}: expected '{wanted}' in: {stderr}");
    assert!(!out.exists(), "{stem}: a refused OAD was left behind");
}

#[test]
fn steps_written_into_union_bytes_201_to_208() {
    let (result, out) = compile(
        "steps_ok",
        "TYPEENTRYINT32(Wheels,,0,500,108,\"\",SHOW_AS_SLIDER|SHOW_AS_LIVE,\"help\", stepUp => 5, stepDown=>2)\n\
         TYPEENTRYFIXED32(Sway,,0,65536,32768,SHOW_AS_SLIDER,\"\",stepUp=>8192)\n\
         TYPEENTRYINT32(Plain,,0,100,7,\"\",SHOW_AS_SLIDER,\"\")",
    );
    assert!(result.status.success(), "{}", String::from_utf8_lossy(&result.stderr));
    let oad = std::fs::read(&out).unwrap();
    let wheels = entry_named(&oad, "Wheels");
    assert_eq!(i32_at(wheels, 925), 5);
    assert_eq!(i32_at(wheels, 929), 2);
    assert!(wheels[933..979].iter().all(|&b| b == 0), "union bytes 209..254 must stay zero");
    let sway = entry_named(&oad, "Sway");
    assert_eq!((i32_at(sway, 925), i32_at(sway, 929)), (8192, 0));
    let plain = entry_named(&oad, "Plain");
    assert!(plain[925..979].iter().all(|&b| b == 0), "a field without steps keeps zero bytes");
}

#[test]
fn steps_refuse_a_negative_step() {
    refused("steps_negative", "TYPEENTRYINT32(Wheels,,0,500,108,\"\",SHOW_AS_SLIDER,\"\",stepDown=>-1)", "stepDown -1 is negative");
}

#[test]
fn steps_refuse_a_step_larger_than_the_range() {
    refused("steps_too_big", "TYPEENTRYINT32(Wheels,,0,10,5,\"\",SHOW_AS_SLIDER,\"\",stepUp=>11)", "larger than max - min (10)");
}

#[test]
fn steps_refuse_a_radio_button_field() {
    refused(
        "steps_radio",
        "TYPEENTRYINT32(Wheels,,0,2,0,\"A|B|C\",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,\"\",stepUp=>1)",
        "only allowed on SHOW_AS_SLIDER",
    );
}

#[test]
fn steps_refuse_a_number_field() {
    refused("steps_number", "TYPEENTRYINT32(Wheels,,0,500,108,\"\",SHOW_AS_NUMBER,\"\",stepUp=>5)", "only allowed on SHOW_AS_SLIDER");
}
