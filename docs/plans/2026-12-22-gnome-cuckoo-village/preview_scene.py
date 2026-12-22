"""Use the same actor defaults as the playable level in the lighting studies."""
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "wflevels/gnome_cuckoo_village"))
from beech_scene import actor, direct, finish
