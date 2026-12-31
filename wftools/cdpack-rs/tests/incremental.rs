use std::{fs, process::Command};

#[test]
fn unchanged_bundle_is_skipped_and_corrupt_padding_is_repaired() {
    let dir = std::env::temp_dir().join(format!("wf-cdpack-{}", std::process::id()));
    fs::create_dir_all(&dir).unwrap();
    let pack = || {
        let result = Command::new(env!("CARGO_BIN_EXE_cdpack"))
            .current_dir(&dir)
            .args(["shell.fth", "one.iff", "two.iff", "--no-ui-font", "-o", "cd.iff"])
            .output()
            .unwrap();
        let log = String::from_utf8(result.stderr).unwrap();
        assert!(result.status.success(), "{}", log);
        log.contains("up to date")
    };
    fs::write(dir.join("shell.fth"), b"shell").unwrap();
    fs::write(dir.join("one.iff"), vec![1; 65536]).unwrap();
    fs::write(dir.join("two.iff"), b"L4xx").unwrap();
    let output = dir.join("cd.iff");
    assert!(!pack());
    let modified = output.metadata().unwrap().modified().unwrap();
    assert!(pack());
    assert_eq!(output.metadata().unwrap().modified().unwrap(), modified);
    fs::write(dir.join("two.iff"), b"L4yy").unwrap();
    assert!(!pack());
    let expected = fs::read(&output).unwrap();
    let mut damaged = expected.clone();
    *damaged.last_mut().unwrap() = 1;
    fs::write(&output, damaged).unwrap();
    assert!(!pack());
    assert_eq!(fs::read(&output).unwrap(), expected);
    fs::remove_dir_all(dir).unwrap();
}
