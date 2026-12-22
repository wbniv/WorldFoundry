"""Count exported mesh triangles by visibility mailbox for the Beech diagnostics."""

from collections import Counter
from pathlib import Path
import re
import struct

level = Path("wflevels/gnome_cuckoo_village")
counts = Counter()
actors = Counter()
for obj in (level / "gnome_cuckoo_village.lev").read_text().split("{ 'OBJ'")[1:]:
    match = re.search(r'''"Mesh Name" } { 'STR' "([^"]+.iff)"''', obj)
    if not match:
        continue
    mailbox = int(re.search(r""""Visibility Mailbox" } { 'DATA' (\d+)l""", obj)[1])
    group = {8: "home", 9: "cap", 10: "ice"}.get(mailbox // 100, str(mailbox))
    model = (level / match[1]).read_bytes()
    assert model[:4] == b"MODL"
    end = 8 + struct.unpack_from("<I", model, 4)[0]
    pos = 8
    while pos < end:
        tag, length = struct.unpack_from("<4sI", model, pos)
        if tag == b"FACE":
            assert length % 8 == 0
            counts[group] += length // 8
            actors[group] += 1
        pos += 8 + ((length + 3) // 4) * 4
for group, count in counts.most_common():
    print(f"{group:8} {actors[group]:4} {count:6}")
