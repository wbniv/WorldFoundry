# Shackleton Shift · The sky from Connecting Ridge

**Desktop implementation · 21 December 2026** · [Village](2026-12-20-shackleton-shift-cuckoo-village.md) · [50E and the crew](2026-12-21-shackleton-astronaut-rig.md)

At **00:00 UTC on 21 December 2026**, face the airlock from the Still camera. Earth is **6.14° left** of the centreline and **5.97° above** the local horizontal. The Sun is **36.60° right** and just **0.73° up**. Whether either disk clears the ridge depends on the terrain. On December 15 Earth’s centre was almost exactly on the horizontal. A week later it is below it.

**Design decision** · Lock the camp to NASA’s Connecting Ridge terrain grid. Let the date, the observer and the terrain decide the view. Frame the camera around those constraints. Retire the fixed 4° elevation, the enlarged 3° Earth study and the guarantee of a reveal on every lap.

![NASA visualization from the rim of Shackleton crater](2026-12-21-shackleton-sky/nasa-shackleton.jpg)

**Visual reference** · NASA Goddard Scientific Visualization Studio, [Earth and Sun from the Moon’s South Pole](https://science.nasa.gov/svs/earth-and-sun-from-the-moons-south-pole/), visualization 4944. Use the black sky, the sharp limb and the orientation of Earth as guides. The camera in this visualization is on Shackleton’s rim at the pole. Its ±1.5° description of the Sun applies there. Connecting Ridge sits about 16.28 km from the pole. Its Sun can climb higher.

## In the player

![Journey 40 seconds into December 21 UTC. Earth clears the ridge above the right habitat.](../diagnostics/shackleton-sky-2026-12-21/SkyPass.png)

**Journey at 00:00:40 UTC** · Look just above the habitat to the right of the clock. The camera moves past the tower to reveal Earth. At the Still eye the tower can hide the same disk.

![Survey view at 00:00 UTC on December 21. Earth is left of centre and the Sun is low at right.](../diagnostics/shackleton-sky-2026-12-21/Survey21.png)

**Matched survey views** · [8 December](../diagnostics/shackleton-sky-2026-12-21/Survey8.png) · [15 December](../diagnostics/shackleton-sky-2026-12-21/Survey15.png) · [21 December](../diagnostics/shackleton-sky-2026-12-21/Survey21.png). The inspection camera looks along +Y above the work yard. The Sun can be behind the observer. Compare projected directions with the chart in section 3.

The [level implementation](../../wflevels/shackleton_shift_cuckoo_village/lunar_sky.py) uses two 3D spheres. Earth is a rotating textured globe and the Sun is self-lit. Their model radii are 4.6 m and 1.72 m. Each centre stays at radius divided by the sine of its apparent half-angle from the camera. This reproduces angular size without placing either sphere at an astronomical distance. A separate directional light follows the incoming solar ray. The sky matte carries 288 catalogue stars.

The [VM test](../../tests/test_shackleton_shift.py) measured a worst centre-direction error of 0.0049° across the 1,488 hourly comparisons below. It also checks angular size, light direction, globe rotation, switches, room containment and UTC conversion. The dated captures are from desktop. Cast playback and timed performance comparisons remain open.

## 1 · Where the camp stands

[NASA’s Moon Base FAQ](https://www.nasa.gov/moon-base-frequently-asked-questions/) identifies the south polar region. I found no NASA designation of a final habitat pad. For this village we adopt the [Moon Site 01 reference sample](../../wflevels/moon_site01/terrain_heights.json) in [NASA Goddard’s LOLA Site 01, Connecting Ridge](https://pgda.gsfc.nasa.gov/data/LOLA_5mpp/) between Shackleton and de Gerlache. NASA lists Shackleton rim separately as Site 04. The clock yard placement and building headings are project choices.

| Survey quantity | Value used |
|---|---|
| Body-fixed reference | MOON_ME_DE421, lunar Mean Earth / Polar Axis, planetocentric latitude, east-positive longitude |
| Projection | South polar stereographic, central meridian 0°, scale 1 at −90°, no false offsets, spherical radius 1,737,400 m |
| [NASA elevation raster](https://pgda.gsfc.nasa.gov/data/LOLA_5mpp/Site01/Site01_final_adj_5mpp_surf.tif) | Site01_final_adj_5mpp_surf.tif, 3,200 × 3,200 area pixels, 5 m per pixel |
| Upper left corner | X = −19,000 m, Y = −4,000 m. Columns increase eastward on the map, rows run down. |
| Geometric tile centre | X = −11,000 m, Y = −12,000 m → 89.463163° S, 222.510447° E |
| **Clock yard origin** | Zero-based column 1600, row 1600, pixel centre X = −10,997.5 m, Y = −12,002.5 m |
| **Camp coordinates** | **89.463157757° S, 222.498015092° E** or **137.501984908° W** |
| Ground at origin | +1,944.767 m above the reference sphere. World Z = 0 here. |
| Reference observer | 3.4 m over the origin, radial distance 1,739.348167 km. Actual camera positions add their own local offsets. |

The extra digits allow a round trip to the selected pixel. They do not imply sub-metre survey accuracy. The earlier 227° E estimate fails this projection check. The raster has an even number of rows and columns, so its geometric centre falls between samples.

For map metres X and Y and radius R, compute ρ = hypot(X, Y), latitude = 2 atan(ρ / (2R)) − π/2 and longitude = atan2(X, Y) modulo 2π. The order of X and Y matters near this pole.

## 2 · Which way the clock faces

Keep the village aligned with the NASA map. At the origin, world +X follows increasing grid X and +Y follows increasing grid Y. +Z is radial up. Bearings run clockwise from lunar true north through east. The [current camera path](../../wflevels/shackleton_shift_cuckoo_village/layout.py) starts at (0, −20.5, 3.4) m and looks at (0, 0, 3.55) m.

| Direction | True azimuth | Meaning in the level |
|---|---:|---|
| +Y | 137.501985° | From the Still eye toward the tower |
| +X | 227.501985° | Screen right in the Still view |
| −Y | 317.501985° | Clock face outward toward the viewer |
| −X | 47.501985° | Screen left in the Still view |

For a local east, north, up vector (E, N, U), let B = 137.501985°. Transform directions once into the level frame.

```text
X = E cos(B) − N sin(B)
Y = E sin(B) + N cos(B)
Z = U
```

For a body at true azimuth A and elevation h, the equivalent vector is (cos(h) sin(A − B), cos(h) cos(A − B), sin(h)). Use radians inside trigonometric functions. A body at A = B and h = 0 must land on +Y. A body 90° clockwise must land on +X. The Still optical axis pitches up about 0.42°. Elevations in the tables use the local horizontal.

## 3 · Calculated sky

![Earth sits 6.14° left of the clock and the Sun 36.60° right. The lower plot tracks hourly elevations for December.](2026-12-21-shackleton-sky/sky.svg)

**Reading the chart** · The upper panel shows a cropped angular view along the Still camera’s bearing. The 0° line marks the local horizontal. The ridge and buildings can hide either disk. The lower panel follows both centres hourly, including the days when Earth drops below that line. [Regenerate the chart](2026-12-21-shackleton-sky/chart.py) from the CSV below.

[Hourly reference data · December 2026](2026-12-21-shackleton-sky/december-2026.csv) · [Reproduction script](2026-12-21-shackleton-sky/reference.py)

Each pair below gives apparent centre azimuth and elevation in degrees at the reference observer. Diameters use spherical radii of 6,371 km and 695,700 km. The terrain horizon is a separate calculation. A positive elevation alone cannot establish visibility.

| UTC in December 2026 | Earth A / h | Earth diameter | Sun A / h | Sun diameter |
|---|---:|---:|---:|---:|
| 01 · 00:00 | 144.163 / −2.046 | 1.939° | 57.579 / +1.758 | 0.540° |
| 08 · 00:00 | 140.858 / −7.136 | 1.811° | 332.308 / +1.918 | 0.542° |
| 15 · 00:00 | 131.817 / −0.041 | 1.824° | 247.004 / +1.161 | 0.542° |
| **21 · 00:00** | **131.366 / +5.968** | **1.990°** | **174.106 / +0.729** | **0.541°** |
| 21 · 12:00 | 132.092 / +5.997 | 2.005° | 168.042 / +0.727 | 0.541° |
| 28 · 00:00 | 143.874 / −1.802 | 1.982° | 89.228 / +1.100 | 0.541° |

At 00:00 UTC on the 21st the calculated ranges are 366,808 km to Earth and 147,441,784 km to the Sun. At the centre of a 60° vertical field, the disks span about 22 and 6 pixels at 720p, or 33 and 9 pixels at 1080p.

| December hourly sample extrema | Earth | Sun |
|---|---:|---:|
| Lowest centre | −7.264° on 07 Dec 02:00 UTC | +0.727° on 21 Dec 11:00 UTC |
| Highest centre | +6.000° on 21 Dec 09:00 UTC | +1.989° on 05 Dec 14:00 UTC |
| Angular diameter | 1.796°–2.048° | 0.540°–0.543° |

These are extrema of 744 samples per body during one month. They are unsuitable as annual limits or as clamps. Earth’s bearing spans 129.600°–145.070° in this sample. The Sun crosses 0° between 17:00 and 18:00 UTC on December 5. Use that pair to test interpolation across north.

## 4 · Reproduce the numbers

The [reference generator](2026-12-21-shackleton-sky/reference.py) checks the DEM checksum and reads the pixel centre from its GeoTIFF metadata. It converts UTC to ephemeris time with [NAIF’s leap-second kernel](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/lsk/naif0012.tls). [JPL SPICE spkcpo](https://naif.jpl.nasa.gov/pub/naif/toolkit_docs/C/cspice/spkcpo_c.html) evaluates Earth and Sun relative to the station on the Moon with converged light time and stellar aberration (CN+S), in the observer frame at reception. Project each vector on the local east, north and radial up axes. No atmospheric refraction is applied.

Download the elevation raster linked above and the four kernels into a separate data directory. Keep large source files outside the level bundle.

| Input | Role |
|---|---|
| [de421.bsp](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/spk/planets/a_old_versions/de421.bsp) | Earth, Moon and Sun positions |
| [moon_pa_de421_1900-2050.bpc](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/moon_pa_de421_1900-2050.bpc) | Lunar physical orientation and libration |
| [moon_080317.tf](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/fk/satellites/moon_080317.tf) | Transform between principal axes and the mapping frame |
| [naif0012.tls](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/lsk/naif0012.tls) | UTC conversion for this reference run |

Run from the repository root with Python, NumPy, tifffile and SpiceyPy. Set DATA to the directory containing the five files.

```sh
plan="$PWD/docs/plans/2026-12-21-shackleton-sky"
(cd "$DATA" && python3 "$plan/reference.py") > /tmp/shackleton-december.csv
diff -u "$plan/december-2026.csv" /tmp/shackleton-december.csv
```

The file contains 1,488 rows plus a header. All times are UTC. The last column gives the signed angle from grid +Y, positive to the right. East, north and up are components of a unit vector pointing **towards** the body. The comparison data covers positions and apparent diameters. Surface rotation, phase and visibility need the additional checks below.

## 5 · Offline data and runtime limits

The director uses a harmonic fit covering UTC 2025–2035. The level hides the astronomical layers and reverts to the earlier light outside that window. The [fitter](2026-12-21-shackleton-sky/fit.py) uses daily SPICE samples with six-hour validation and handles the rapid spin of Earth separately. It transforms the IAU Earth and J2000 frames to the lunar grid and checks the pole and prime meridian against the source matrix. Use the four reference kernels above plus [pck00011.tpc](https://naif.jpl.nasa.gov/pub/naif/generic_kernels/pck/pck00011.tpc) for IAU Earth orientation. The [sky asset builder](2026-12-21-shackleton-sky/sky_assets.py) also needs [stars.6.json](https://github.com/ofrohn/d3-celestial/blob/master/data/stars.6.json). See [provenance and licensing](../../wflevels/shackleton_shift_cuckoo_village/textures/PROVENANCE.md).

```sh
plan="$PWD/docs/plans/2026-12-21-shackleton-sky"
(cd "$DATA" && OPENBLAS_NUM_THREADS=1 python3 "$plan/fit.py" && python3 "$plan/sky_assets.py")
cp "$DATA/harmonics.json" "$DATA/sky_assets.json" wflevels/shackleton_shift_cuckoo_village/
```

The distant terrain samples the reference eye out to 7,975 m. The nearby hills and work yard are artistic geometry. Terrain can hide the solar disk without affecting the directional light. Globe shading shares local fill and direct light, so the dark side, eclipse response and terrain shadows are approximations. The star catalogue uses fixed equatorial positions. Annual proper motion and an exposure response for individual stars remain outside this build.

## Original implementation sequence

![Current approach to the 50E clock](../diagnostics/shackleton-50e-2026-12-21/FullFront.png)

**Original desktop build** · The [generator](../../wflevels/shackleton_shift_cuckoo_village/generate.py) already builds three camera-centred [sky mattes](../../wflevels/clock_common/sky_dome.py) with colours #030407, #050608 and #060608. Their radius is 250 m, height 140 m and the camera clips at 0.5 and 420 m. The existing Sun light has a fixed Blender rotation. The astronomical positions above are reference data for the upcoming change.

### A · Time and position

1. Read the [latched wall clock](../../wfsource/source/game/wallclock.hp) once. WALL_DAY counts local days since 2000-01-01. Subtract 60 × WALL_UTC_OFFSET from local seconds of day and carry any date rollover. Keep day and seconds separate for precision. Bangkok 07:00 on 21 December and UTC midnight on the 21st produce the same sky. Clock digits, machinery and the hourly show continue to use local time.
2. Generate a compact, versioned offline ephemeris for the supported date range. Compare interpolated, renormalized direction vectors and ranges against independent SPICE timestamps between samples. Start with hourly knots, refine where required. Record coverage, kernel versions, error and packed size. The December CSV is a test fixture. Never repeat it as an annual loop.
3. Recompute from UTC on startup, seek, resume and time-zone changes. Refresh kernels and regenerate before coverage ends. Expose an explicit unavailable state for dates outside coverage. Check level-side storage and lookup first. Document any required engine extension and obtain approval before engine work.

### B · Render disks and terrain

- Give each body a prelit, camera-centred patch at its physical angular diameter. Use a 128 × 128 Earth source with filtered edges. A 1,024-pixel panorama would give Earth fewer than six horizontal texels. Keep the dark hemisphere opaque. For the flattened dome, mesh latitude is atan2(250 sin(h), 140 cos(h)). Test the negative-Y UV convention and seam.
- Derive Earth’s illuminated fraction from the Earth-to-Sun and Earth-to-observer vectors at the appropriate light time. For phase angle α the fraction is (1 + cos(α)) / 2. Project the bright limb toward the Sun. Use a documented Earth-fixed orientation kernel for the visible continents and pole angle. Verify rotation against a dated reference before accepting it. Do not link Earth’s phase to 50E’s gold day disk.
- Drive the physical directional light from the same solar vector. Check renderer sign with a vertical test post. Shadows extend away from the Sun. Separate work lamps and artistic exposure from celestial positions. Preserve a local-time lighting preview for comparison.
- Sample the surrounding DEM along each line of sight with lunar curvature and observer height. Extend beyond the 16 km tile with adjoining elevation data where needed. Keep terrain and buildings in front of the matte. Evaluate the disk edge against the skyline for partial occultations. Check Earth crossing the solar disk separately. Avoid a binary centre-only visibility switch.
- Keep space near black even in daylight. Use a sparse fixed celestial star catalogue transformed with the Moon’s orientation. Control visibility through exposure. Retain the [sky HOWTO](../howto/cuckoo-clock-village/day-night-and-sky.md) layer ordering and avoid a coloured atmospheric gradient.

### C · Acceptance

| Check | Pass condition |
|---|---|
| Direction | Proposed maximum separation 0.02° per centre from SPICE, including half-hour holdouts, UTC rollover, leap day and 0° bearing crossing. Measure vector angle before rasterization. |
| Angular size | Within 1% of the spherical reference before drawing. Check 720p and 1080p captures with a one-pixel edge allowance. |
| Composition | Compare 8, 15 and 21 December at 00:00 UTC with the same camera. Review the ridge, tower, antenna transit and disk clipping during a full Journey. If the tower hides Earth, move the review camera. Preserve the site and directions. |
| Lighting | Verify the light direction, terrain shadow, Earth phase and terminator. Test simultaneous UTC views in two time zones, local midnight, resume and backwards seeks. |
| Performance | Provide live Earth, Sun disk, solar lighting and Stars controls. Show FPS over time after warmup at fixed camera, UTC, exposure, crew and house count. Record 90 seconds each for baseline, each feature alone, all enabled and baseline again. Record texture pages and APK size. |
| Delivery | Verify the level, time-of-day logic and packed clocks bundle on desktop and both Cast devices through coordinated sessions. Record a full tour and opening before enabling the astronomical sky by default. |

**First review** · Overlay the measured directions on matched Still and Journey views at the three test epochs. Label the projected horizon, actual terrain silhouette and occluded bodies. This separates errors in sky position from the current artistic terrain.
