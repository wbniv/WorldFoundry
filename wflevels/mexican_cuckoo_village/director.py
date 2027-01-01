"""Marigold Plaza's zForth director: the shared kit's (wflevels/marigold_common/marigold_director.py), compiled from
timeline.py one for one, plus this village's own backdrop trial (layout.BACKDROP_MAILBOX).

    script(ix) -> str     ix: actor name -> runtime index (marigold_export.py, in the order it creates the actors)
"""
from __future__ import annotations

import layout as L
import timeline as tl
from marigold_director import ACTORS, Director  # noqa: F401  ACTORS is read by the exporter

D = Director(L, tl.CAMERA, tl.CLOCK, tl.TROUPE, cells=['b'], words=['backdrop'], overrides=[L.BACKDROP_MAILBOX])


def backdrop_words():
    out = [': mc-backdrop', f'  {L.BACKDROP_MAILBOX} mc@ {D.put("b")}']
    for k, key in enumerate(L.BACKDROPS):
        if key in L.BACKDROP_CELLS:
            out.append(f'  {D.get("b")} {k} = if 1 else 0 then {L.BACKDROP_CELLS[key]} mc!')
    out[-1] += ' ;'
    return out


def script(ix):
    return D.script(ix, 'Marigold Plaza director (wflevels/mexican_cuckoo_village/director.py)',
                    extra=backdrop_words(), calls=['mc-backdrop'])
