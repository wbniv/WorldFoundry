#!/usr/bin/env bash
set -e
d="$PWD/build-docker/beech-ground";p=docs/diagnostics/under-the-beech-cast1-2026-12-22/ground;level=gnome_cuckoo_village
if [[ ${WF_GROUND_SHARED_PIVOT:-0} == 1 ]];then d="$d-common";fi
export WF_LEVEL_DIR="$d/$level" WF_LEVEL_OUT_DIR="$d" WF_OAD_DIR="$d/oas" WF_ROTATION_TIMER=1
mkdir -p "$d/$level" "$d/assets"
cp -a wfsource/source/oas/. "$d/oas/"
gzip -dc "wflevels/$level/woodland.json.gz" |python3 -c 'import json,sys; json.dump(json.load(sys.stdin)["groups"],sys.stdout)' >"$d/primitives.json"
sed -i '/^TYPEFOOTER/i\    PROPERTY_SHEET_HEADER(Profiling,1)\n    TYPEENTRYINT32(Ground layout,,0,4,4,"Original|Grid 4|Grid 8|Adaptive|Cycle",SHOW_AS_RADIOBUTTONS|SHOW_AS_LIVE,"Compare independent winter ground meshes")\n    PROPERTY_SHEET_FOOTER' "$d/oas/beechsettings.oas"
(cd "$d/oas" && "$OLDPWD/wftools/oas2oad-rs/target/debug/oas2oad" --prep="$OLDPWD/wftools/prep/prep" --types=types3ds.s --objects-lc=objects.lc -o beechsettings.oad beechsettings.oas)
blender --background --python-exit-code 1 --python "$p/generate.py" >"$d/export.log" 2>&1 || { tail -16 "$d/export.log"|cut -c1-172;exit 1; }
if grep -q 'ERROR:' "$d/export.log";then tail -16 "$d/export.log";exit 1;fi
grep -q '"Ground layout".*4l.*"Cycle"' "$WF_LEVEL_DIR/$level.lev"
grep -q '"Skip unreachable lights".*1l' "$WF_LEVEL_DIR/$level.lev"
bash wftools/wf_blender/build_level_binary.sh "$level" >"$d/binary.log" 2>&1 || { tail -17 "$d/binary.log"|cut -c1-172;exit 1; }
cp "$d/$level-standalone.iff" "$d/beech_ground-standalone.iff"
printf 'title WF Clocks\nprompt Choose a clock\nlevel beech_ground-standalone.iff | Under the Beech\n' >"$d/clocks-menu.manifest"
python3 scripts/pack-clocks-bundle.py --manifest "$d/clocks-menu.manifest" --output "$d/assets/cd.iff" --no-link >"$d/pack.log"
{ cat android/screensaver/src/clocks/assets/wf_args.txt; printf '\n--pacing-profile\n'; } >"$d/assets/wf_args.txt"
tail -2 "$d/pack.log"
