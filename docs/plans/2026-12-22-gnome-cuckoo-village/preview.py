"""Build the production scene with the accelerated camera study selected."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).resolve().parents[3] / "wflevels/gnome_cuckoo_village/generate.py"))
