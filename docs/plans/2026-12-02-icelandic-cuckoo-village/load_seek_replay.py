#!/usr/bin/env python3
"""Replay the engine's cd.iff reads for one level and price them as Android does.

Android serves a *deflated* APK asset through StreamingZipInflater: a forward
AAsset_seek64 inflates and discards the gap, and a backward seek re-inflates the
stream from byte 0 (frameworks/base/libs/androidfw/StreamingZipInflater.cpp,
seekAbsolute). This script walks the same DiskFileHD SeekRandom/ReadBytes
sequence the engine makes when it starts a level, and counts the bytes the
inflater must produce in each stage:

  seek-to-level   game.cc RunGameScript: SeekRandom to the level, before loading:start
  level header    Level::Level up to the "Level::Level: leveldata=" line (RAM, IPLT/DLOG, TOC, ASMP, LVL)
  pre-count       AssetManager::LoadPermanents -> ReadCompactMipAssets (mipstream.hp) with
                  ReadAlignedFileRange (diskrange.hp); this is the phase before assets=0/N
  asset loop      what follows assets=0/N inside LoadPermanents

Divide by the device's inflate rate (cast1: about 77.5 MB/s, fitted in the plan's
"Load time (2026-12-11)" section) to get seconds. A stored (uncompressed) cd.iff
makes every seek O(1), so these costs disappear.

    load_seek_replay.py PACK.apk|cd.iff [LEVEL ...] [--rate MBPS] [--rewinds]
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


def replay(data, level):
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
    for e in ents:
        if e['mip']:
            aligned_range(f, e['poff'], e['psz'], True)
    f.seek(perm_off + perm_len)
    return dict(level_offset=level_off, perm_offset=perm_off, perm_bytes=end - perm_off - 8,
                assets=len(ents), stats=f.stats, rewinds=f.rewinds)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('bundle')
    ap.add_argument('levels', nargs='*', type=int)
    ap.add_argument('--rate', type=float, default=77.5, help='inflate rate in MB/s (cast1: 77.5)')
    ap.add_argument('--rewinds', action='store_true', help='list every backward seek')
    a = ap.parse_args()
    if a.bundle.endswith('.apk'):
        z = zipfile.ZipFile(a.bundle)
        info = z.getinfo('assets/cd.iff')
        print(f'assets/cd.iff: {info.file_size} bytes, '
              f'{"deflated" if info.compress_type == zipfile.ZIP_DEFLATED else "stored"} ({info.compress_size} in the APK)')
        data = z.read('assets/cd.iff')
    else:
        data = open(a.bundle, 'rb').read()
    gtoc = load_toc(Inflater(data), 0)
    levels = a.levels or range(len(gtoc) - 2)   # last entry is the UIFT font chunk
    rate = a.rate * 1e6
    font_off = gtoc[-1][0]
    print(f'UI font read (fresh handle, inflates to the end): {len(data) / rate:.2f} s; UIFT at {font_off / 1e6:.2f} MB')
    print('level  assets  offset MB  seek s  header s  pre-count s (rewinds)  loop s')
    for lv in levels:
        r = replay(data, lv)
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
