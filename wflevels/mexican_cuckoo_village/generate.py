"""Export Marigold Plaza's grey-box: this village's layout and scene through the shared kit's exporter.

    blender --background --python-exit-code 1 --python wflevels/mexican_cuckoo_village/generate.py

Run by build.sh in the Blender container; the gates and the export are wflevels/marigold_common/marigold_export.py's.
Plan: docs/plans/2026-12-12-mexican-cuckoo-village.md, "Implementation phases", rows 1 and S.
"""
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / 'wftools'), str(HERE)]
import layout as L  # noqa: E402  (it puts wflevels/marigold_common on the path)
import timeline as tl  # noqa: E402
import director  # noqa: E402
import scene  # noqa: E402
from marigold_export import export  # noqa: E402

export(HERE, 'Marigold Plaza', L, tl, director, scene.build())
