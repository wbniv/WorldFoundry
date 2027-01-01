"""Marigold Plaza's zForth director: the shared kit's (wflevels/marigold_common/marigold_director.py), compiled from
timeline.py one for one.

    script(ix, fields) -> str     ix: actor name -> runtime index (marigold_export.py, in the order it creates the
                                  actors); fields: a setting's name -> its field index in MexicanVillageSettings
"""
from __future__ import annotations

import layout as L
import timeline as tl
from marigold_director import Director

D = Director(L, tl.CAMERA, tl.CLOCK, tl.TROUPE, tl.LIFE)
ACTORS = D.actors


def script(ix, fields):
    return D.script(ix, 'Marigold Plaza director (wflevels/mexican_cuckoo_village/director.py)', fields)
