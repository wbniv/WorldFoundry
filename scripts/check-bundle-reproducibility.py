#!/usr/bin/env python3
"""Rebuild game bundles twice from the inputs in one committed revision."""
import argparse
import hashlib
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def git(*args):
    return subprocess.check_output(['git', '-C', str(ROOT), *args])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--ref', default='HEAD', help='committed revision (default: HEAD)')
    args = parser.parse_args()
    sha = git('rev-parse', '--verify', args.ref + '^{commit}').decode().strip()
    manifests = ['wflevels/clocks-menu.manifest', 'wflevels/aquarium-menu.manifest',
                 'wflevels/smb-menu.manifest', 'wflevels/main-cd.manifest']
    single_levels = ['aquarium', 'condo_639_640', 'snowgoons', 'qbert_practice']
    paths = ['wftools/cdpack-rs', 'wfsource/source/game/shell.fth',
             'wfsource/source/game/shell-menu.fth', 'wfsource/source/game/ui-font.wfga',
             *(f'wflevels/{name}-standalone.iff' for name in single_levels), *manifests]
    manifest_levels = {}
    for manifest in manifests:
        manifest_levels[manifest] = []
        for line in git('show', f'{sha}:{manifest}').decode().splitlines():
            parts = line.split('|', 1)[0].split()
            if len(parts) == 2 and parts[0] == 'level':
                path = str(Path(manifest).parent / parts[1])
                paths.append(path)
                manifest_levels[manifest].append(path)
    with tempfile.TemporaryDirectory(prefix='wf-bundle-repro-') as directory:
        scratch = Path(directory)
        archive = subprocess.Popen(['git', '-C', str(ROOT), 'archive', sha, '--', *dict.fromkeys(paths)],
                                   stdout=subprocess.PIPE)
        try:
            subprocess.run(['tar', '-xf', '-', '-C', str(scratch)], stdin=archive.stdout, check=True)
        finally:
            archive.stdout.close()
        if archive.wait() != 0:
            raise RuntimeError('could not archive committed bundle inputs')
        subprocess.run(['cargo', 'build', '--release', '--locked', '--offline', '--manifest-path',
                        str(scratch / 'wftools/cdpack-rs/Cargo.toml')], check=True)
        packer = scratch / 'wftools/cdpack-rs/target/release/cdpack'
        game = scratch / 'wfsource/source/game'
        recipes = {
            'clocks': [game / 'shell-menu.fth', '--manifest', scratch / manifests[0]],
            'aquarium-menu': [game / 'shell-menu.fth', '--manifest', scratch / manifests[1]],
            'aquarium': [game / 'shell.fth', scratch / 'wflevels/aquarium-standalone.iff'],
            'smb-menu': [game / 'shell-menu.fth', '--manifest', scratch / manifests[2]],
            'smb': [game / 'shell.fth', *(scratch / p for p in manifest_levels[manifests[2]])],
            'desktop': [game / 'shell.fth', *(scratch / p for p in manifest_levels[manifests[3]])],
        }
        for name in single_levels[1:]:
            recipes[name] = [game / 'shell.fth', scratch / f'wflevels/{name}-standalone.iff']
        for name, inputs in recipes.items():
            hashes = []
            for attempt in (1, 2):
                output = scratch / f'{name}-{attempt}.iff'
                subprocess.run([str(packer), *map(str, inputs), '-o', str(output)],
                               cwd=scratch, check=True, capture_output=True)
                with output.open('rb') as data:
                    digest = hashlib.sha256()
                    for block in iter(lambda: data.read(1024 * 1024), b''):
                        digest.update(block)
                    hashes.append(digest.hexdigest())
                output.unlink()
            if hashes[0] != hashes[1]:
                raise RuntimeError(f'{name} bundle is not reproducible: {hashes}')
            print(f'{name}: {hashes[0]} (two identical builds from {sha})', flush=True)


if __name__ == '__main__':
    main()
