#!/usr/bin/env bash
# Pack each version alone into a copy of a signed Clocks APK: pack.sh BASE_APK (from the worktree root)
set -euo pipefail
case "${1:-}" in -h|--help|"") sed -n 2p "$0"; exit 0;; esac
SRC=$1; O=$(cd "$(dirname "$0")" && pwd); T=$HOME/android-sdk-local/build-tools/34.0.0
for v in textured solid; do mkdir -p build-pier/$v; cp "$O/$v-standalone.iff" build-pier/$v/mondriaan_cuckoo_village-standalone.iff
printf '%s\n' "title Pier Boogie test" 'prompt Choose a clock' 'level mondriaan_cuckoo_village-standalone.iff | Pier Boogie | Pier Boogie' > build-pier/$v/clocks-menu.manifest; done
scripts/in-linux-container.sh bash -c 'set -e; cargo build --release --quiet --manifest-path wftools/cdpack-rs/Cargo.toml 2>/dev/null; for v in textured solid; do python3 scripts/pack-clocks-bundle.py --manifest build-pier/$v/clocks-menu.manifest --output build-pier/$v/cd.iff --no-link; done'
for v in textured solid; do d=$(mktemp -d); mkdir -p "$d/assets"; cp build-pier/$v/cd.iff "$d/assets/"; cp build-pier/$v/clocks-menu.manifest "$d/assets/levels.manifest"
 printf -- '--vram-slot-width=2048\n--vram-slot-height=1024\n--frame-profile\n' > "$d/assets/wf_args.txt"; cp "$SRC" "$d/u.apk"
 ( cd "$d"; zip -q -d u.apk assets/cd.iff 'META-INF/*'; zip -q -X -0 u.apk assets/cd.iff; zip -q -X -9 u.apk assets/levels.manifest assets/wf_args.txt )
 "$T/zipalign" -f -p 4 "$d/u.apk" "$O/pier-$v.apk"; "$T/apksigner" sign --ks "$HOME/.android/debug.keystore" --ks-pass pass:android --key-pass pass:android "$O/pier-$v.apk" 2>/dev/null; "$T/apksigner" verify "$O/pier-$v.apk" 2>/dev/null; rm -r "${d:?}"; done
python3 - "$O" <<'P'
import zipfile,sys,hashlib
z=[zipfile.ZipFile(f'{sys.argv[1]}/pier-{v}.apk') for v in('textured','solid')]
h=[{n:hashlib.sha256(a.read(n)).hexdigest() for n in a.namelist() if not n.startswith('META-INF')} for a in z]
d=[n for n in h[0] if h[0][n]!=h[1].get(n)]; print('differ:',d); assert d==['assets/cd.iff'] and set(h[0])==set(h[1])
P
sha256sum "$O"/*.apk; ls -la "$O"/*.apk
