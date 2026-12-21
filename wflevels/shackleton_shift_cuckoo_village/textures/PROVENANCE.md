# Shackleton Shift surface kit

Generated 2026-12-20 with the built-in image generator from [the exact prompt](prompts/surface-kit.txt). [Original PNG](src/surface-kit.png). The four source quadrants are visually distinct. The fabric edge seams and cell spacing vary slightly. Trim each patch independently and test wrapped ground, UV seams and mip gutters before packing. This is a concept source, pending bake tests.

## Astronomical sky

- Earth uses the existing [Moon Site 01 Blue Marble texture](../../moon_site01/earth.tga) at 128 × 64. The level copies the file byte for byte for the texture packer.
- The 288 bright stars are the magnitude 3.5 and brighter subset of Olaf Frohn’s [D3-Celestial stars.6.json](https://github.com/ofrohn/d3-celestial/blob/master/data/stars.6.json). The coordinates are in degrees. [BSD license](star-catalog-license.txt).
- The skyline uses [NASA LOLA Site 01](https://pgda.gsfc.nasa.gov/data/LOLA_5mpp/Site01/Site01_final_adj_5mpp_surf.tif). The [asset generator](../../../docs/plans/2026-12-21-shackleton-sky/sky_assets.py) samples every 0.5° in azimuth from 210 m to 7,975 m at 5 m intervals. It subtracts the observer height and a spherical curvature approximation. The filter omits terrain beyond that radius.
