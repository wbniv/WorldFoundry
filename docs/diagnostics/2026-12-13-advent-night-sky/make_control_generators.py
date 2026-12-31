#!/usr/bin/env python3
"""Write the generators of the no-sky (control) and no-sky, no-LOD (nolod) startup controls.

Run in the Blender container in a checkout of fdf4f0e97, the last commit with ADVENT_SKY_DIAGNOSTIC.
The README beside this file has the steps.
"""
from pathlib import Path
root=Path('/src')
source=(root/'wflevels/advent_24_buildings/blender_create_advent_24_buildings.py').read_text()
C=[("HERE = Path(__file__).resolve().parent","HERE = Path('/src/wflevels/advent_24_buildings')"),
("NAME += '_night_sky_diagnostic'","NAME += '_night_sky_control'"),
('for phase_index in range(moon_forth.MOON_PHASE_COUNT):','for phase_index in range(0):'),
('for group in range(L.SKY_STAR_GROUPS):','for group in range(0):'),
('for ring in range(L.SKY_GLOW_RINGS):','for ring in range(0):'),
("director['wf_Script'] = forth.director_script(idx, MODE, fields)",
 "forth.sky_words = lambda ix, fields: [': av-sky ;']\nmoon_forth.definitions = lambda: ''\ndirector['wf_Script'] = forth.director_script(idx, MODE, fields)")]
for b,a in C:
    assert source.count(b)==1,(source.count(b),b)
    source=source.replace(b,a)
o=root/'build-docker/advent-night-sky'
o.mkdir(parents=True,exist_ok=True)
(o/'control_generator.py').write_text(source)
n=source.replace("NAME += '_night_sky_control'","NAME += '_night_sky_nolod'")
k="forth.sky_words = lambda ix, fields: [': av-sky ;']"
assert n.count(k)==1
n=n.replace(k,k+"\nforth.detail_lod_words = lambda ix, fields: [': LOD_MASTER 398 ;', ': LOD_VIS_BASE 980 ;', ': LOD_COUNT 24 ;', ': av-detail-lod LOD_COUNT 0 do LOD_MASTER av@ LOD_VIS_BASE i + av! loop ;']")
(o/'nolod_generator.py').write_text(n)
