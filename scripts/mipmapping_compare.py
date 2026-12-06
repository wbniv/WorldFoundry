#!/usr/bin/env python3
"""Run coordinator-owned, per-level mipmapping comparisons and save JSON.

The input matrix names prepared single-level APK pairs and their restoration
APK. It is deliberately validated before any device session: missing variants
must never become a misleading off/on result.
"""
from __future__ import annotations

import argparse
import bisect
import hashlib
import itertools
import json
from pathlib import Path
import re
import shutil
import struct
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
MANIFESTS = {"aquarium": ROOT / "wflevels/aquarium-menu.manifest",
             "clocks": ROOT / "wflevels/clocks-menu.manifest"}
JOB = re.compile(r"Accepted (J-[a-f0-9]{12}):")


def roster(path: Path) -> list[str]:
    ids = []
    for line in path.read_text().splitlines():
        match = re.match(r"\s*level\s+(\S+)-standalone\.iff\s*\|", line)
        if match:
            ids.append(match.group(1))
    if not ids or len(ids) != len(set(ids)):
        raise ValueError(f"empty or duplicate level roster: {path}")
    return ids


def atlas_dimensions(path: Path) -> list[int] | None:
    if not path.is_file():
        return None
    with path.open("rb") as stream:
        header = stream.read(18)
    if len(header) != 18 or header[2] != 2:
        return None
    return list(struct.unpack_from("<HH", header, 12))


def source_dimensions(path: Path) -> list[int] | None:
    if not path.is_file():
        return None
    with path.open("rb") as stream:
        header = stream.read(24)
    if header.startswith(b"\x89PNG\r\n\x1a\n") and len(header) >= 24:
        return list(struct.unpack_from(">II", header, 16))
    if path.suffix.lower() == ".tga" and len(header) >= 18:
        return list(struct.unpack_from("<HH", header, 12))
    return None


def source_alpha(path: Path) -> dict:
    if not path.is_file():
        return {"status": "missing"}
    with path.open("rb") as stream:
        header = stream.read(18)
        if (path.suffix.lower() == ".tga" and len(header) == 18 and
                header[:3] == b"\0\0\2" and header[16] == 16):
            width, height = struct.unpack_from("<HH", header, 12)
            pixels = stream.read(width * height * 2)
            if len(pixels) != width * height * 2:
                return {"status": "invalid"}
            transparent = partial = 0
            for (pixel,) in struct.iter_unpack("<H", pixels):
                transparent += pixel == 0
                partial += pixel > 0x8000
            return {"status": "scanned_rgb555", "transparent_texels": transparent,
                    "partially_transparent_texels": partial}
    return {"status": "not_scanned", "reason": "source format requires decoded image inspection"}


def audit_level(level: str) -> dict:
    directory = ROOT / "wflevels" / level
    lev = directory / (level + ".lev")
    source = lev.read_text(errors="replace") if lev.is_file() else ""
    manifest = directory / (level + ".iff.txt")
    iff = manifest.read_text(errors="replace") if manifest.is_file() else ""
    flags = directory / "textile.flags"
    flag_text = flags.read_text(errors="replace") if flags.is_file() else ""
    asset_list = directory / "asset.inc"
    entries = re.findall(r"ROOM_ENTRY\(\s*([^,\s]+)", asset_list.read_text(errors="replace")) if asset_list.is_file() else []
    textures = set()
    missing_meshes = []
    for name in entries:
        mesh = directory / name
        if not mesh.is_file():
            missing_meshes.append(name)
            continue
        textures.update(match.decode("ascii") for match in re.findall(rb"[A-Za-z0-9_-]+\.(?:tga|png|jpg)", mesh.read_bytes(), re.I))
    return {
        "level_source": str(lev.relative_to(ROOT)) if lev.is_file() else None,
        "settings_names_in_source": sorted(set(re.findall(r"\{ 'NAME' \"([^\"]*Settings)\" \}", source))),
        "time_words_in_source": sorted(set(re.findall(r"INDEXOF_(?:TIME|DELTA_TIME|WALL_(?:HOUR|MINUTE|SECOND|DAY))", source))),
        "source_manifest_room_count": len(re.findall(r"\{\s*'RM\d+'", iff)) if iff else None,
        "generated_atlas_dimensions": {name: atlas_dimensions(directory / (name + ".tga")) for name in ("Perm", "Room0")},
        "declared_mipmap_textures": re.findall(r"(?m)^MIPMAP_TEXTURES=(.*)$", flag_text),
        "mesh_count": len(entries), "missing_meshes": missing_meshes,
        "texture_references": [{"name": name, "dimensions": source_dimensions(directory / name),
                                 "exists_in_level_directory": (directory / name).is_file(),
                                 "alpha": source_alpha(directory / name),
                                 "eligibility": "requires material and alpha review"} for name in sorted(textures)],
        "texture_inventory_note": "Names are scanned from local mesh files, not a complete material or runtime-residency analysis.",
        "status": "unverified: source artifacts may be stale; runtime allocation and material eligibility require checks",
    }


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def inspect_pair(entry: dict, level: str) -> dict:
    if not isinstance(entry.get("eligible"), bool):
        raise ValueError(f"{level}: eligible must be true or false after inspecting its textures")
    if not entry["eligible"] and not entry.get("eligibility_reason"):
        raise ValueError(f"{level}: an ineligible level needs an explanation")
    result = {}
    libs = []
    bundles = []
    other_entries = []
    for variant in ("off", "on"):
        apk = Path(entry[variant]).resolve(strict=True)
        with zipfile.ZipFile(apk) as archive:
            manifest = archive.read("assets/levels.manifest").decode()
            ids = [m.group(1) for m in re.finditer(r"(?m)^level\s+(\S+)-standalone\.iff\s*\|", manifest)]
            if ids != [level]:
                raise ValueError(f"{apk}: expected only {level}, found {ids}")
            names = sorted(n for n in archive.namelist() if n.startswith("lib/") and n.endswith(".so"))
            if not names:
                raise ValueError(f"{apk}: no native libraries")
            libs.append({n: hashlib.sha256(archive.read(n)).hexdigest() for n in names})
            bundles.append(archive.read("assets/cd.iff"))
            other_entries.append({n: hashlib.sha256(archive.read(n)).hexdigest() for n in archive.namelist()
                                  if n != "assets/cd.iff" and not n.startswith("META-INF/") and not n.endswith("/")})
        result[variant] = {"apk": str(apk), "sha256": sha(apk)}
    if libs[0] != libs[1]:
        raise ValueError(f"{level}: off/on native libraries differ")
    if other_entries[0] != other_entries[1]:
        raise ValueError(f"{level}: non-bundle APK entries differ")
    if result["off"]["sha256"] == result["on"]["sha256"] and entry.get("eligible", True):
        raise ValueError(f"{level}: identical APKs cannot establish mipmapping on/off")
    if len(bundles[0]) != len(bundles[1]):
        raise ValueError(f"{level}: off/on bundles differ in size")
    differences = list(itertools.islice((i for i, (a, b) in enumerate(zip(*bundles)) if a != b), 2))
    if entry.get("eligible", True) and len(differences) != 1:
        raise ValueError(f"{level}: expected one setting byte difference; found {len(differences)} or more")
    if len(differences) > 1:
        raise ValueError(f"{level}: more than one bundle byte differs")
    if differences and (bundles[0][differences[0]], bundles[1][differences[0]]) != (0, 1):
        raise ValueError(f"{level}: expected the setting byte to change from 0 to 1")
    result["bundle_difference_offsets"] = differences
    result["native_libraries"] = libs[0]
    result["eligible"] = entry.get("eligible")
    result["eligibility_reason"] = entry.get("eligibility_reason")
    result["texture_inventory"] = entry.get("texture_inventory")
    return result


def memory(path: Path) -> dict:
    text = path.read_text(errors="replace")
    gl = re.search(r"(?m)^\s*GL mtrack\s+(\d+)", text)
    pss = re.search(r"TOTAL PSS:\s*(\d+)", text)
    rss = re.search(r"TOTAL RSS:\s*(\d+)", text)
    return {"gl_mtrack_kib": int(gl[1]) if gl else None,
            "total_pss_kib": int(pss[1]) if pss else None,
            "total_rss_kib": int(rss[1]) if rss else None,
            "note": "Android process snapshot, not peak or physical VRAM capacity"}


def parse_run(folder: Path) -> dict:
    summary = json.loads((folder / "summary.json").read_text())
    present = json.loads((folder / "presents-ns.json").read_text())
    if not present or any(a >= b for a, b in zip(present, present[1:])):
        raise ValueError(f"missing or unordered presentation timestamps in {folder}")
    windows = [(bisect.bisect_left(present, t + 5_000_000_000) - i) / 5
               for i, t in enumerate(present) if t + 5_000_000_000 <= present[-1]]
    refresh_ns = float(summary.get("refresh_ms", 0)) * 1_000_000
    histogram = {}
    if refresh_ns:
        for a, b in zip(present, present[1:]):
            bucket = str(max(1, round((b - a) / refresh_ns)))
            histogram[bucket] = histogram.get(bucket, 0) + 1
    return {"fps": summary["fps"], "weakest_5s_fps": min(windows) if windows else None,
            "frames": summary.get("frames"), "sampling_holes": summary.get("sampling_holes"),
            "missed_refresh_percent": summary.get("missed_refresh_percent"),
            "refresh_interval_histogram": histogram if refresh_ns else None,
            "available_system_memory_kib": None,
            "available_system_memory_note": "not provided by coordinator memory snapshot",
            "engine_arena_high_water_bytes": None,
            "engine_arena_note": "not extracted from coordinator evidence",
            "gpu_utilization_percent": None,
            "gpu_utilization_note": "no GPU utilization counter in coordinator evidence",
            "presentation_timestamps": str(folder / "presents-ns.json"),
            "memory": memory(folder / "meminfo.txt"), "evidence": str(folder)}


def task(*args: str) -> str:
    if args[0] == "chromecast:watch":
        subprocess.run(["task", *args], cwd=ROOT, check=True)
        return ""
    p = subprocess.run(["task", *args], cwd=ROOT, text=True, stdout=subprocess.PIPE,
                       stderr=subprocess.STDOUT, check=True)
    return p.stdout


def save(path: Path, value: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    temporary.replace(path)


def freeze(source: dict, directory: Path) -> Path:
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / (source["sha256"] + ".apk")
    if path.exists():
        if sha(path) != source["sha256"]:
            raise ValueError(f"frozen APK hash mismatch: {path}")
        return path
    if shutil.disk_usage(directory).free < Path(source["apk"]).stat().st_size + 512 * 1024 * 1024:
        raise ValueError(f"not enough free disk space to freeze {source['apk']} with 512 MiB headroom")
    temporary = path.with_suffix(".tmp")
    shutil.copyfile(source["apk"], temporary)
    if sha(temporary) != source["sha256"]:
        temporary.unlink()
        raise ValueError(f"APK changed while freezing: {source['apk']}")
    temporary.replace(path)
    return path


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--matrix", type=Path, help="JSON: app -> level -> off/on/restore APK paths")
    parser.add_argument("--out", type=Path, default=ROOT / "build/mipmapping-comparison")
    parser.add_argument("--device", default="chromecast-test-01")
    parser.add_argument("--duration", type=int, default=30)
    parser.add_argument("--warmup", type=int, default=70)
    parser.add_argument("--level", action="append", help="level ID to run; repeat for a subset")
    parser.add_argument("--preflight", action="store_true", help="validate inputs without using a device")
    parser.add_argument("--audit", action="store_true", help="inventory local roster sources without using a device")
    args = parser.parse_args()
    expected = {app: roster(path) for app, path in MANIFESTS.items()}
    selected = set(args.level or [level for values in expected.values() for level in values])
    known = {level for values in expected.values() for level in values}
    if selected - known:
        raise ValueError(f"unknown levels: {sorted(selected - known)}")
    if args.audit:
        revision = subprocess.run(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True, capture_output=True, check=True).stdout.strip()
        audit = {"version": 1, "git_head": revision,
                 "source_artifact_warning": "Local files may be stale or modified; this is not a cooked runtime verification.",
                 "rosters": expected, "levels": {app: {level: audit_level(level) for level in levels if level in selected}
                                                 for app, levels in expected.items()}}
        path = args.out.resolve() / "source-audit.json"
        save(path, audit)
        print(path)
        return 0
    if args.matrix is None:
        raise ValueError("--matrix is required for a comparison; --audit inventories sources without APKs")
    matrix = json.loads(args.matrix.read_text())
    rows = []
    for app, levels in expected.items():
        for level in levels:
            if level not in selected:
                continue
            entry = matrix.get(app, {}).get(level)
            if not entry:
                raise ValueError(f"missing prepared off/on/restore APKs for {app}/{level}")
            details = inspect_pair(entry, level)
            restore = Path(entry["restore"]).resolve(strict=True)
            rows.append({"app": app, "level": level, **details,
                         "restore": {"apk": str(restore), "sha256": sha(restore)}})
    results = {"version": 1, "device": args.device, "duration_seconds": args.duration,
               "warmup_seconds": args.warmup, "rosters": expected, "levels": rows}
    out = args.out.resolve()
    save(out / "preflight.json", results)
    if args.preflight:
        print(out / "preflight.json")
        return 0
    previous_path = out / "results.json"
    if previous_path.exists():
        previous = json.loads(previous_path.read_text())
        if (previous.get("device"), previous.get("duration_seconds"), previous.get("warmup_seconds")) != (args.device, args.duration, args.warmup):
            raise ValueError("existing campaign has different device or timing; use another output directory")
        old_rows = {(row["app"], row["level"]): row for row in previous.get("levels", [])}
        for row in rows:
            old = old_rows.get((row["app"], row["level"]))
            if old:
                if any(old[key]["sha256"] != row[key]["sha256"] for key in ("off", "on", "restore")):
                    raise ValueError(f"{row['level']}: APK changed since the campaign started")
                for key in ("job", "runs", "receipt", "comparison", "complete", "mip_residency_verified", "verification_note"):
                    if key in old:
                        row[key] = old[key]
    for row in rows:
        if row.get("complete"):
            print(f"{row['app']}/{row['level']}: already complete", flush=True)
            continue
        folder = out / row["app"] / row["level"]
        frozen = {key: str(freeze(row[key], out / "frozen")) for key in ("off", "on", "restore")}
        recipe = {"workflow": "variant-benchmark", "app": row["app"], "apk": frozen["on"],
                  "restore_apk": frozen["restore"], "trace": "idle", "duration": args.duration,
                  "warmup": args.warmup, "runs": 1, "variants": [
                      {"label": "off1", "apk": frozen["off"]},
                      {"label": "on", "apk": frozen["on"]},
                      {"label": "off2", "apk": frozen["off"]}]}
        save(folder / "recipe.json", recipe)
        if "job" not in row:
            output = task("chromecast:submit", f"DEVICE={args.device}", f"RECIPE={folder / 'recipe.json'}", "ASYNC=true")
            match = JOB.search(output)
            if not match:
                raise ValueError(f"coordinator did not return a job ID: {output}")
            row["job"] = match[1]
            save(out / "results.json", results)
        print(f"{row['app']}/{row['level']}: {row['job']}", flush=True)
        try:
            task("chromecast:watch", f"JOB={row['job']}")
            evidence = folder / "evidence"
            if not (evidence / "receipt.json").exists():
                task("chromecast:evidence", f"JOB={row['job']}", f"OUT={evidence}")
            receipt = json.loads((evidence / "receipt.json").read_text())
            if (receipt.get("status") != "succeeded" or receipt.get("health") != "ready" or
                    not receipt.get("journal") or any(not item.get("restored") for item in receipt["journal"])):
                raise ValueError(f"job did not succeed and restore: {row['job']}")
            runs = {label: parse_run(evidence / label / "run-1") for label in ("off1", "on", "off2")}
            for label, result in runs.items():
                if result["sampling_holes"] is None or result["sampling_holes"]:
                    raise ValueError(f"{row['level']} {label}: missing or incomplete presentation data")
            row["runs"] = runs
        except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
            row["error"] = str(error)
            save(out / "results.json", results)
            raise
        off_fps = (row["runs"]["off1"]["fps"] + row["runs"]["off2"]["fps"]) / 2
        on_fps = row["runs"]["on"]["fps"]
        row["comparison"] = {"off_mean_fps": off_fps, "on_fps": on_fps,
                             "delta_fps": on_fps - off_fps,
                             "delta_percent": (on_fps - off_fps) / off_fps * 100 if off_fps else None,
                             "interpretation": "off/on control only; level has no eligible textures" if not row["eligible"]
                             else "matched setting comparison; review visual quality and sampling gaps"}
        row.pop("error", None)
        row["receipt"] = str(evidence / "receipt.json")
        row["mip_residency_verified"] = False
        row["verification_note"] = "APK byte difference is checked; runtime mip residency and the field identity still need verification"
        row["complete"] = True
        save(out / "results.json", results)
    print(out / "results.json")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError, subprocess.CalledProcessError) as error:
        print(f"mipmapping comparison: {error}", file=sys.stderr)
        sys.exit(1)
