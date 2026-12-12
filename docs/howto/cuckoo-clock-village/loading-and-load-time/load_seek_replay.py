#!/usr/bin/env python3
"""Replay the engine's cd.iff reads for one level and price them as Android would if the bundle were deflated.

The standard copy for village and pack work (sub-HOWTO: docs/howto/cuckoo-clock-village/loading-and-load-time.md).

Android serves a *deflated* APK asset through StreamingZipInflater: a forward
AAsset_seek64 inflates and discards the gap, and a backward seek re-inflates the
stream from byte 0 (frameworks/base/libs/androidfw/StreamingZipInflater.cpp,
seekAbsolute). A *stored* asset is mapped, so every seek is free; every APK must
store its bundles (scripts/check-screensaver-apk-assets.py). This script walks the
same DiskFileHD SeekRandom/ReadBytes sequence the engine makes when it starts a
level, and counts the bytes the inflater would produce in each stage:

  seek-to-level   game.cc RunGameScript: SeekRandom to the level, before loading:start
  level header    Level::Level up to the "Level::Level: leveldata=" line (RAM, IPLT/DLOG, TOC, ASMP, LVL)
  pre-count       AssetManager::LoadPermanents reading the PERM chunk; the phase before assets=0/N
  asset loop      what follows assets=0/N inside LoadPermanents

--engine a2 (the default) replays the current reader, asset/permread.hp ReadPermanentAssets:
one seek and one forward read of the whole chunk. --engine 5d2c651b9 replays the older
per-asset reader (ReadCompactMipAssets with ReadAlignedFileRange), which seeks back about
twice per asset; keep it to price an old APK or to show what a piecewise reader costs.

Divide by the device's inflate rate (cast1: about 77.5 MB/s, fitted against four cast1
launches) to get seconds. With a stored bundle the cost is the level's own bytes read
once (--read-rate, assumed 100 MB/s, not measured).

    load_seek_replay.py PACK.apk|cd.iff [LEVEL ...] [--rate MBPS] [--rewinds] [--engine a2|5d2c651b9]
    load_seek_replay.py --sweep [LABEL=]PATH[,MANIFEST] ...   # markdown table, every level of every bundle
"""
import argparse
import struct
import zipfile

S = 2048


def le(b, o):
    return struct.unpack_from('<I', b, o)[0]


class Inflater:
    def __init__(self, data):
        self.d, self.pos, self.cur = data, 0, 0
        self.phase, self.stats, self.rewinds = 'init', {}, []

    def _cost(self, n, rewind):
        st = self.stats.setdefault(self.phase, [0, 0])
        st[0] += n
        st[1] += rewind

    def seek(self, p):
        if p % S:
            raise ValueError(f'unaligned seek {p}')
        if p < self.cur:
            self._cost(p, 1)
            self.rewinds.append((self.phase, p, self.cur))
        elif p > self.cur:
            self._cost(p - self.cur, 0)
        self.cur = self.pos = p

    def read(self, n):
        if n % S or self.pos % S:
            raise ValueError(f'unaligned read {self.pos}+{n}')
        self._cost(n, 0)
        out = self.d[self.pos:self.pos + n]
        self.pos += n
        self.cur = self.pos
        return out


def aligned_range(f, off, size, preserve=True):
    """diskrange.hp ReadAlignedFileRange."""
    prev, out, pos, rem = f.pos, bytearray(), off, size
    first = pos % S
    if first:
        f.seek(pos - first)
        sc = f.read(S)
        c = min(rem, S - first)
        out += sc[first:first + c]
        pos += c
        rem -= c
    whole = rem // S * S
    if whole:
        f.seek(pos)
        out += f.read(whole)
        pos += whole
        rem -= whole
    if rem:
        f.seek(pos)
        out += f.read(S)[:rem]
    if preserve and f.pos != prev:
        f.seek(prev)
    return bytes(out)


def load_toc(f, toc_off):
    """disktoc.cc DiskTOC::LoadTOC."""
    f.seek(toc_off)
    mem = f.read(S)
    entries = []
    for i in range(le(mem, 12) // 12):
        _tag, off, sz = struct.unpack_from('<4sii', mem, 16 + 12 * i)
        entries.append((off + toc_off, sz + (S - sz % S)))
    return entries


def replay(data, level, engine='a2'):
    f = Inflater(data)
    f.phase = 'game TOC + shell script'
    gtoc = load_toc(f, 0)
    f.seek(gtoc[0][0])
    f.read(gtoc[0][1])
    level_off = gtoc[1 + level][0]
    f.phase = 'seek-to-level'
    f.seek(level_off + S)
    f.phase = 'level header'
    ram_start = f.pos
    ram = f.read(S)
    ram_size = le(ram, 4)
    for tag in (b'IPLT', b'DLOG'):            # level.cc: optional locators in RAM padding
        for off in range(44, min(ram_size + 8, S) - 11, 4):
            if ram[off:off + 4] == tag:
                resume = f.pos
                f.seek(ram_start + le(ram, off + 4))
                f.read(le(ram, off + 8))
                f.seek(resume)
    ltoc = load_toc(f, f.pos)
    f.seek(ltoc[0][0])                        # LoadLevelData: ASMP
    m = f.read(S)
    ms = le(m, 4)
    ms += S - ms % S
    if ms > S:
        f.seek(ltoc[0][0] + S)
        f.read(ms - S)
    f.seek(ltoc[1][0])                        # LVL
    f.read(ltoc[1][1])
    f.phase = 'pre-count'
    perm_off, perm_len = ltoc[2]
    f.seek(perm_off)
    prev = f.pos
    if engine == 'a2':                        # asset/permread.hp: one forward read, parsed in memory
        f.read(perm_len)
        ents, cur = [], perm_off + 8
        end = perm_off + 8 + le(data, perm_off + 4)
        while cur < end:
            sz = le(data, cur + 4)
            ents.append(cur)
            cur += 8 + ((sz + 3) & ~3)
        f.phase = 'asset loop'                # every level uploads from memory: no reads
        return dict(level_offset=level_off, perm_offset=perm_off, perm_bytes=end - perm_off - 8,
                    assets=len(ents), stats=f.stats, rewinds=f.rewinds)
    hdr = aligned_range(f, perm_off, 8, False)
    if hdr[:4] != b'PERM':
        raise ValueError('no PERM chunk')
    end, cur, ents = perm_off + 8 + le(hdr, 4), perm_off + 8, []
    while cur < end:                          # pass 1: asset headers
        h = aligned_range(f, cur, 12, False)
        tot = 8 + ((le(h, 4) + 3) & ~3)
        ents.append(dict(off=cur, len=tot, poff=cur + 12, psz=le(h, 4) - 4, id=le(h, 8)))
        cur += tot
    pages = 0
    for e in ents:                            # pass 2: permanent RMUV
        if (e['id'] >> 24) == 5 and (e['id'] & 0xfff) == 0xfff:
            r = aligned_range(f, e['poff'], e['psz'], False)
            for i in range(le(r, 8)):
                v = r[12 + i * 48 + 46] | (r[12 + i * 48 + 47] << 8)
                if (v & 1) and (v >> 1) & 31:
                    pages |= 1 << ((v >> 1) & 31)
    for e in ents:
        idx = e['id'] & 0xfff
        page = (idx - 0xd00) // 16 + 1 if idx >= 0xd00 else 0
        e['mip'] = (e['id'] >> 24) == 1 and 0xd00 <= idx < 0xef0 and idx & 15 and bool(pages & (1 << page))
    for e in ents:                            # pass 3: copy every non-mip asset
        if not e['mip']:
            aligned_range(f, e['off'], e['len'], False)
    if f.pos != prev:                         # RestorePosition
        f.seek(prev)
    f.phase = 'asset loop'
    for e in ents:                            # AssetSlot: RestoreTextureMip(*mipDisk, ..., false) per streamed level
        if e['mip']:
            aligned_range(f, e['poff'], e['psz'], False)
    f.seek(perm_off + perm_len)
    return dict(level_offset=level_off, perm_offset=perm_off, perm_bytes=end - perm_off - 8,
                assets=len(ents), stats=f.stats, rewinds=f.rewinds)


def manifest_names(text):
    """Level names from a levels.manifest / *-menu.manifest (`level <file> | <menu name> ...`)."""
    names = []
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith('level '):
            parts = [p.strip() for p in line[6:].split('|')]
            names.append(parts[1] if len(parts) > 1 and parts[1] else parts[0])
    return names


def bundles_of(spec):
    """(label, bundle bytes, stored?, level names) for SPEC = [LABEL=]PATH[,MANIFEST]: an .apk gives each assets/*.iff."""
    label, _, rest = spec.rpartition('=') if '=' in spec else ('', '', spec)
    path, _, manifest = rest.partition(',')
    names = manifest_names(open(manifest, encoding='utf-8').read()) if manifest else []
    if path.endswith('.apk'):
        z = zipfile.ZipFile(path)
        listed = names or (manifest_names(z.read('assets/levels.manifest').decode()) if 'assets/levels.manifest' in z.namelist() else [])
        for info in z.infolist():
            if info.filename.startswith('assets/') and info.filename.endswith('.iff'):
                yield (f'{label or path.rsplit("/", 1)[-1]} {info.filename[7:]}', z.read(info.filename),
                       info.compress_type == zipfile.ZIP_STORED, listed)
    else:
        yield label or path.rsplit('/', 1)[-1], open(path, 'rb').read(), None, names


def level_count(data):
    """Level entries of a GAME bundle: TOC entries tagged L4 (the shell script is first, UIFT last)."""
    mem = data[:S]
    return [i - 1 for i in range(le(mem, 12) // 12) if mem[16 + 12 * i:20 + 12 * i] == b'L4\0\0']


def price(data, level, engine='a2', rate=77.5e6, read_rate=100e6):
    """Seconds for one level: each stage if the bundle were deflated, and the stored estimate.

    deflated_fixed is the UI font read (the whole bundle) plus the seek to the level and its header,
    paid before the loading counter can start; deflated_precount is the PERM read plus any rewinds in
    the counted loop; stored_precount is the PERM chunk read once at read_rate."""
    r = replay(data, level, engine)
    st = r['stats']
    g = lambda k: st.get(k, [0, 0])
    return dict(level=level, assets=r['assets'], level_offset=r['level_offset'], perm_bytes=r['perm_bytes'],
                rewinds=sum(g(k)[1] for k in ('level header', 'pre-count', 'asset loop')),
                precount_rewinds=g('pre-count')[1],
                font=len(data) / rate, seek=g('seek-to-level')[0] / rate, header=g('level header')[0] / rate,
                deflated_fixed=(len(data) + g('seek-to-level')[0] + g('level header')[0]) / rate,
                deflated_precount=(g('pre-count')[0] + g('asset loop')[0]) / rate,
                stored_precount=r['perm_bytes'] / read_rate)


def sweep(specs, rate, read_rate, flag, engine='a2'):
    """One markdown row per level of every bundle: priced deflated, and stored."""
    print('| Bundle | # | Level | Bundle MB | Level offset MB | PERM MB | Assets | Backward seeks | '
          'Deflated: font + seek + header s | Deflated: pre-count s | Stored: pre-count s |')
    print('|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    flagged = []
    for spec in specs:
        for label, data, stored, names in bundles_of(spec):
            levels = level_count(data)
            for lv in levels:
                name = names[lv] if len(names) == len(levels) else f'level {lv}'
                try:
                    r = replay(data, lv, engine)
                except (ValueError, struct.error, IndexError) as error:
                    print(f'| {label} | {lv} | {name} | {len(data) / 1e6:.1f} | | | | | replay failed: {error} | | |')
                    continue
                st = r['stats']
                g = lambda k: st.get(k, [0, 0])
                fixed = (len(data) + g('seek-to-level')[0] + g('level header')[0]) / rate
                pre = (g('pre-count')[0] + g('asset loop')[0]) / rate
                after = r['perm_bytes'] / read_rate
                rewinds = sum(g(k)[1] for k in ('level header', 'pre-count', 'asset loop'))
                mark = ' **⚠**' if pre > flag else ''
                if pre > flag:
                    flagged.append(f'{label} #{lv} {name}: {pre:.1f} s')
                print(f"| {label} | {lv} | {name} | {len(data) / 1e6:.1f} | {r['level_offset'] / 1e6:.2f} | "
                      f"{r['perm_bytes'] / 1e6:.2f} | {r['assets']} | {rewinds} | {fixed:.2f} | {pre:.2f}{mark} | {after:.2f} |")
    print(f'\nFlagged over {flag:g} s if deflated: {len(flagged)}')
    for line in flagged:
        print(f'- {line}')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('bundle', nargs='+', help='PACK.apk or cd.iff, then level numbers; with --sweep, [LABEL=]PATH[,MANIFEST] ...')
    ap.add_argument('--rate', type=float, default=77.5, help='inflate rate in MB/s (cast1: 77.5)')
    ap.add_argument('--read-rate', type=float, default=100.0,
                    help='with --sweep: MB/s for reading PERM once from a stored bundle (assumed, not measured)')
    ap.add_argument('--sweep', action='store_true', help='a markdown table over every level of every bundle given')
    ap.add_argument('--flag', type=float, default=2.0, help='with --sweep: flag levels whose pre-count exceeds this (s)')
    ap.add_argument('--rewinds', action='store_true', help='list every backward seek')
    ap.add_argument('--engine', choices=['5d2c651b9', 'a2'], default='a2',
                    help='the PERM reader to replay: a2, the current single forward read (default), or the older per-asset reads')
    a = ap.parse_args()
    if a.sweep:
        return sweep(a.bundle, a.rate * 1e6, a.read_rate * 1e6, a.flag, a.engine)
    path, levels = a.bundle[0], [int(x) for x in a.bundle[1:]]
    if path.endswith('.apk'):
        z = zipfile.ZipFile(path)
        info = z.getinfo('assets/cd.iff')
        print(f'assets/cd.iff: {info.file_size} bytes, '
              f'{"deflated" if info.compress_type == zipfile.ZIP_DEFLATED else "stored"} ({info.compress_size} in the APK)')
        data = z.read('assets/cd.iff')
    else:
        data = open(path, 'rb').read()
    gtoc = load_toc(Inflater(data), 0)
    levels = levels or level_count(data)
    rate = a.rate * 1e6
    font_off = gtoc[-1][0]
    print(f'UI font read (fresh handle, inflates to the end): {len(data) / rate:.2f} s; UIFT at {font_off / 1e6:.2f} MB')
    print('level  assets  offset MB  seek s  header s  pre-count s (rewinds)  loop s')
    for lv in levels:
        r = replay(data, lv, a.engine)
        st = r['stats']
        g = lambda k: st.get(k, [0, 0])
        print(f"L{lv:<5d} {r['assets']:6d}  {r['level_offset'] / 1e6:9.2f}  {g('seek-to-level')[0] / rate:6.2f}  "
              f"{g('level header')[0] / rate:8.2f}  {g('pre-count')[0] / rate:11.2f} ({g('pre-count')[1]:2d})        "
              f"{g('asset loop')[0] / rate:6.2f}")
        if a.rewinds:
            for phase, p, cur in r['rewinds']:
                print(f'         rewind to {p / 1e6:8.3f} MB from {cur / 1e6:8.3f} MB  ({phase})')


if __name__ == '__main__':
    main()
