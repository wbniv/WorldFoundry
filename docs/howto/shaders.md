# How to try and integrate a World Foundry shader

**Start with a disposable desktop preview.** You can change a running scene through the debug bridge without rebuilding the engine. To give individual surfaces different shaders in a shipped level, follow the [material shader implementation plan](../plans/2026-12-20-material-shaders.md).

| What you want to do | Available path |
|---|---|
| Test a GLSL idea in a running scene | Use the mainline GL debug bridge below |
| Watch raised paint respond to light | Use the separate `midnight-impasto` worktree |
| Add a built-in effect to an engine build | Follow the integration checklist below after engine approval |
| Select a shader by FOURCC per Blender material or reload just one shader | [Verified on Linux desktop GL](#verify-material-shaders-on-desktop-gl) |

## Try a UV diagnostic in five minutes

This test colours the surfaces by texture coordinates. Red increases with U, green with V. A sudden colour jump can reveal a UV seam. A solid patch can be a fixed palette coordinate. Expect the scene to lose its ordinary lighting, texturing and fog during the test. The replacement affects draws using the general GL program.

Run from the repository root on Linux. Use a free local port and a separate preview window. The example uses the built Midnight Painters level, its launcher, and Python 3.10 or newer. If the local desktop engine is missing, build it first with the project's Linux container.

```sh
scripts/in-linux-container.sh scripts/build-wf-game-container.sh
```

In terminal one, launch the level. Leave this process running.

```sh
WF_WALL_CLOCK=10:08:00@0 bash wflevels/midnight_painters/run.sh \
  '--property=MidnightPaintersSettings.Camera motion=1' \
  --debug-bind 127.0.0.1 --debug-port 18941
```

In terminal two, from the same checkout, send a complete vertex and fragment pair. The Python client handles JSON escaping and the newline framing. The renderer supplies the GLSL version and precision header.

```sh
PYTHONPATH=tests python3 - <<'PY'
from debug_bridge_client import BridgeClient

vert = """
layout(location=0) in vec3 a_pos;
layout(location=2) in vec2 a_uv;
uniform mat4 u_mvp;
out vec2 uv;
void main() {
    gl_Position = u_mvp * vec4(a_pos, 1.0);
    uv = a_uv;
}
"""
frag = """
in vec2 uv;
out vec4 frag;
void main() {
    frag = vec4(fract(uv), 0.22, 1.0);
}
"""
client = BridgeClient(port=18941, timeout=30)
try:
    client.send(dict(op="set_shader", vert=vert, frag=frag))
    reply = client.wait_for(
        lambda m: m.get("op") in ("shader_reloaded", "error"), timeout=20
    )
    if reply is None:
        raise SystemExit("No shader reply. Check the port and engine log.")
    if reply["op"] == "error":
        raise SystemExit(reply.get("log") or str(reply))
    print(reply["op"])
finally:
    client.close()
PY
```

**Check the result.** Look for `shader_reloaded` and a coloured scene. UVs on a packed page may cover only a narrow colour range. To magnify them, change `fract(uv)` to `fract(uv * 16.0)` and send the pair again.

**Test recovery.** Replace `0.22` with an undefined name such as `missingBlue` and resend. Expect a compiler log and the last working image. The bridge swaps programs only after a successful compile and link. A successful custom reload disables the built-in specializations, including the experimental paint path. **Close and relaunch the preview** to restore the built-ins. Disconnecting the client leaves the replacement active.

See [the bridge implementation](../../engine/stubs/debug_server.cc), [Python client](../../tests/debug_bridge_client.py) and [reload regression tests](../../tests/test_phase_b.py).

## Check impasto in the shipping renderer

Desktop GL, Android GLES 3 and WebGL 2 share the built-in `IMPA` and `SKYI` programs. [Platform checks and Metal sequence](../plans/2026-12-20-impasto-all-platforms.md) track the port. Live controls work independently of desktop shader source reload.

In The Midnight Painters, choose Still and Day. Switch **Surface relief** between 100 and 0. Watch the yellow café plaster while the dial and sky remain unchanged. The director writes a multiplier to mailbox 578. The renderer applies it only to `IMPA` before recording a draw. A value of 100 preserves each material’s own strength. Zero uses the ordinary program.

## Try the painted sky

Run `wflevels/midnight_painters/run.sh` with the [current desktop build](../../wflevels/midnight_painters/README.md). In Level Settings select Still, then Night. Switch Painted sky between Prelit and Impasto. Vary Sky relief and toggle Night stars. Choose Day to check that stars and their halos disappear completely.

The `SKYI` material uses an opaque prelit mesh matte. Its `RLF ` companion packs slopes in red and green and a star mask in blue. The material strength scales the live relief control. The Midnight Painters director writes effective hours, relief and star weight into mailboxes 573–575. The engine indicates support in 576. The prelit layers use the same camera-centred geometry and independent night timing. The scoped reload example below applies to `IMPA` only.

Metal uses the same slope maps, material values and time palette. Its separate MSL variants bind a companion texture and three parameter vectors at fragment index 2. Run `python3 -m pytest -q tests/test_metal_style_variants.py` on a Mac with the macOS and iPhoneOS Metal tools to compile both variants. Compare the shipping engine at the same camera poses before signing off Apple rendering.

## Try the original impasto experiment on the haystacks and café

These commands assume the existing experimental worktree and its local build. Start from the main checkout. The three extra controls and the comparison captures live in that worktree.

```sh
cd .worktrees/midnight-impasto
xdg-open "$PWD/docs/investigations/impasto/index.html"
WF_WALL_CLOCK=10:08:00@1 bash wflevels/midnight_painters/run.sh \
  '--property=MidnightPaintersSettings.Camera motion=1' \
  '--property=MidnightPaintersSettings.Impasto relief=60' \
  '--property=MidnightPaintersSettings.Sun bearing=90' \
  '--property=MidnightPaintersSettings.Sweep light=1'
```

| Live control | Default | How to use it |
|---|---:|---|
| Impasto relief | 0% | Start at 60%. Set zero for the ordinary material program. |
| Sun bearing | 58° | Hold at 30°, then 150° to compare opposite edges. |
| Sweep light | Off | Oscillate ±65° about the bearing over 20 seconds. Keep the clock advancing. |

1. In the browser choose **Haystack** and drag the divider through one gold stroke. Change bearing and follow its edges. The highlights should move across the stroke while the underlying colour stays attached to the mesh.
2. Choose **Café**. Inspect the plaster and compare the dial at the same bearing. The dial should remain identical across relief settings. The actual sun also changes ordinary lighting, so compare each raised image with the flat one at the same angle.
3. Choose **Farm**. Look for fine highlights breaking up in the distance. Review the moving preview for shimmer. Still frames alone cannot test stability.
4. From the worktree root run `python3 docs/investigations/impasto/check.py` to check the saved pairs. The worktree's `docs/investigations/impasto/README.md` gives the capture and live sweep commands.

The experiment derives slopes and a gloss mask from the pigment image. The shading changes inside each silhouette. A gap between straw pieces, a hard outline or a mismatched stroke scale needs mesh or UV work. Colour-derived ridges can also misread a dark painted mark as a depression. For deliberate control, author a separate height field.

## Author lighting in Blender

Select a mesh, then open **Material Properties → World Foundry Shader**. Assign a separate material slot to the faces that emit or receive the effect. The built-in controls are stored as material properties. A Principled BSDF emission value alone will not opt into World Foundry bloom.

| Blender choice | Authoring steps | Engine behaviour |
|---|---|---|
| Standard | Keep the dial, cage bars, leaves and other ordinary surfaces here. | The surface can cover a light without emitting its own halo. |
| Emission · `EMIS` | Assign the flame faces. Set **Emission power** from 0 to 16. The garden flame uses 4 and the hour petals use 0.9. | The base colour supplies the hue. Power is stored in `ESTR`. The scene decides how far it spreads. |
| Lightmap · `LMAP` | Use an opaque lit diffuse texture, and enter the irradiance TGA filename. In **Object Data Properties → UV Maps**, keep the diffuse coordinates first and add a second layer for the bake. | The exporter splits vertices at seams in either map. The second set is stored as two normalized 16-bit components per vertex in `UV2 ` (fourth byte is a space). |
| Water reflection · `WATR` | Assign only the horizontal water faces. Use a normal pond texture for their base colour. | The moving light produces a broken reflection while the water and reflection controls are on. |

**Unwrap UV2** with non-overlapping islands inside the unit square. Leave space for edge dilation. UV1 may reuse a patch of bark or stone across many faces. UV2 should give each lit face a distinct patch of illumination. The exporter validates the layer count and range. Inspect overlaps in Blender before baking. The shader panel lists both UV layer names and warns when the irradiance file field is empty or a second map is missing. Layer order controls export even when the second layer is selected for editing. On import the second layer is named **Lightmap**. Keep cutout, prelit, palette and modulated faces in separate material slots. Each slot selects one shader, so a lightmap cannot be combined with Impasto on the same slot.

[Compare the same daylight view with the bake switched off and on](../diagnostics/faery-garden-2026-12-21/README.md#what-uv2-changes).

**Rebake the garden** after moving the banks, bridge, oak or bench. From the checkout root run the following commands.

```sh
blender -b -t 4 --python-exit-code 1 -P wflevels/faery_garden/lightmaps.py
bash scripts/clocks-levels.sh update faery_garden
```

The bake stores linear RGB with 0.5 as the neutral multiplier, a padded 1024 × 512 atlas, and a JSON record of the geometry and image hashes. The regular build checks those hashes and packages the texture. Optional houses, faeries and moving props stay outside this bake.

Use **Lighting view** in Færy Garden to inspect 0 final, 1 emission, 2 filtered bloom or 3 local lighting. Set **Scene bloom** off to isolate authored emitters. Change **Exposure** separately from **Bloom intensity** and **Bloom radius**. A point light or an `EMIS` slot activates scene lighting automatically. The optional `scenelighting.inc` group supplies shared image controls. Færy Garden and Under the Beech use this path.

The [lighting HOWTO](lighting.md) shows which parts belong to the slot, the mesh instance, the Point and the view. Its seven captures compare independent switches on two copies of one shared mesh. See [scripted light controls](../reference/scripted-light-controls.md) for exact mailbox names and ranges.

For a portable lantern, give the wick an `EMIS` slot and keep the cage opaque. Attach the Light OAD to a native Blender Point. Set its colour, energy and custom distance in Blender. The exporter divides energy by 4π and uses seven world units when custom distance is off. Parent the point to the carrying actor or set **Linked light** on that actor. If you use both, they must identify the same owner. Bone parenting is unsupported. One primary point can use a **Light blocker** actor’s bounding box. Up to eight more active points can illuminate nearby receivers.

Use **Emission scale** on the mesh actor to control its luminous slots. Set **Receive local light** off on a dial that must remain legible. The script mailboxes `EMISSION_SCALE` and `RECEIVE_LOCAL_LIGHT` affect only that instance. Write `POINT_POWER`, `POINT_RANGE` and `POINT_SHADOW` on the light itself. To extinguish the entire lantern, set both emission scale and point power to zero.

See the [desktop lighting examples](../plans/2026-12-22-gnome-cuckoo-village.md#one-lighting-system-for-any-level). The [lighting review](../diagnostics/faery-garden-2026-12-21/README.md) shows the resulting desktop views.

## Read a material by FOURCC

The [implementation plan](../plans/2026-12-20-material-shaders.md) uses a FOURCC, a four-byte ASCII code, to identify a shader and each of its inputs. The unscoped diagnostic above replaces the general GL program. The scoped command below targets the impasto program.

In Blender, open **Material Properties → World Foundry Shader** on a lit, opaque, textured wall. Choose **Impasto** and enter the relief filename. The model stores `IMPA`. A second wall can use the same shader with a lower strength.

| Blender control | FOURCC | What to check in the exported material |
|---|---|---|
| Shader | `IMPA` | The shader chunk for this material slot |
| Base colour | `DIFF` | The slot's existing texture in `MATL` |
| Relief texture | `'RLF '` | A separate relief map. The fourth byte is a space. |
| Strength | `STRN` | 0.60 before 16.16 encoding |
| Gloss | `GLOS` | 30% sets the reflected intensity |
| Roughness | `RGHN` | 80% spreads the highlight |

**When inspecting an IFF dump**, match the children of `MSHD` to `MATL` slots in order. Two adjacent `IMPA` chunks can represent different materials. Within each slot, look up the inputs by tag. An empty `STND` chunk selects ordinary shading. If all slots are ordinary, the exporter omits `MSHD`.

**When targeting a reload**, the scoped command takes `IMPA`. It updates every material using that shader. To adjust just one wall, change that material's `STRN` value. Preserve all four bytes when copying a code, especially the trailing space in `"RLF "`.

## Verify material shaders on desktop GL

Use Linux, Blender 5, Pillow, a built Midnight Painters level and the Linux build container. Run these commands from the checkout root. The fixture copies the level into `build-docker/shader-test/` before replacing the road mesh in that copy.

```sh
cargo build --offline --release --manifest-path wftools/textile-rs/Cargo.toml
bash tests/build_material_shader_fixture.sh
scripts/in-linux-container.sh scripts/build-wf-game-container.sh
scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" python3 tests/material_shader_gl.py /build/wf-game/src/engine/wf_game
```

The [Blender fixture](../../tests/material_shader_fixture.py) puts six slots on one mesh. Its base texture is 64 × 64 and its relief map is 128 × 128. Supply linear data in the relief map. Red and green encode U and V slopes with neutral 128 and scale 120. Blue masks the highlights. The shader derives the tangent directions from UVs and fades relief at a distance. Use ordinary shading for transparent, palette, repeating or prelit surfaces.

The [live test](../../tests/material_shader_gl.py) compares panel interiors in static and streamed draws. Inspect `static-before.png`, `static-green.png`, `static-after-error.png` and `static-reset.png` in the test directory. The four middle panels turn green. Invalid replacements leave them green. Reset restores the original shading. Insert `env WF_STATIC_MESH_TEST=loss:9` before `python3` in the final command to exercise simulated resource loss.

For your own preview, pass a complete source pair and a distinct request ID to the connected bridge client. The live test includes a minimal diagnostic pair.

```python
client.material_shader("IMPA", "preview-1", vertex_source, fragment_source)
client.material_shader("IMPA", "restore-1")  # Restore the built-in program
```

The linked program must keep `u_mvp` (mat4), `u_impasto` (vec3), `u_reliefUV` (vec4), `u_tex` and `u_relief` (both sampler2D) active. The three impasto components are strength, gloss and roughness. To regenerate the FOURCC header after editing the registry, run `python3 wftools/wf_blender/material_shaders.py`.

## Integrate a built-in shader

Engine changes require prior discussion and explicit approval. Start a proposal with one scene, the affected surfaces, the texture inputs, a zero-effect reference and the fallback on each backend. The following checklist describes the existing code paths.

| Step | Where to work | What to verify |
|---|---|---|
| Choose the scope | [Game camera](../../wfsource/source/game/camera.cc), [graphics camera](../../wfsource/source/gfx/camera.cc) | Use camera style state for scene-wide effects. Surface-specific effects need a material selector. |
| Define the inputs | [Blender exporter](../../wftools/wf_blender/export_level.py), [material loader](../../wfsource/source/gfx/rendobj3.cc) | Identify the material slot, texture pages, UV transforms and colour spaces. Check the exported mesh and packed page. |
| Carry draw state | [Backend interface](../../wfsource/source/gfx/renderer_backend.hp), [wrapper](../../wfsource/source/gfx/glpipeline/backend_factory.cc) | Keep queued geometry with its original state. Forward changes through recording and replay. |
| Submit geometry | [Streaming](../../wfsource/source/gfx/glpipeline/rendobj3.cc), [static meshes](../../wfsource/source/gfx/glpipeline/static_mesh.cc) | Exercise both paths, including compact normals. Split batches when bindings or program state differ. |
| Build and select GL variants | [Modern GL](../../wfsource/source/gfx/glpipeline/backend_modern.cc) | Follow `kVS`, `kFS`, `LinkBuiltinProgram`, `FetchUniformLocations` and `Flush`. Handle style switches, custom reload and context recreation. |
| Match other targets | [Metal backend](../../wfsource/source/gfx/metal/backend_metal.mm) | Verify the matching MSL implementation and explicitly test fallback on unsupported paths. |

### Keep the shader contract intact

- Desktop GL injects GLSL 330 core. Android GLES and WebGL 2 inject GLSL ES 300 with high precision for floats and integers. Omit `#version` in bridge sources.
- The built-in vertex locations are 0 position, 1 colour, 2 UV, 3 normal, 4 opacity, 5 dark palette and 6 light palette. Read the current declarations in `kVS` before copying an example. The compact mesh path decodes normals before lighting.
- Keep light vectors and normals in the same space. Perturb the normal before fog and preserve opacity, palette handling and cutouts. Never sample a relief map for an unrelated material.
- The bridge binds uniforms the backend knows about. A new sampler or slider needs host-side binding. Use a constant for a first diagnostic.
- For a level setting, follow the existing OAS registration and generated header/schema workflow. Expose each independently tested feature live. Hold camera and lighting steady for comparisons.

### Troubleshooting

| Symptom | Check first |
|---|---|
| No response | Verify the localhost port, both nonempty sources, and a running render loop. |
| Compilation or link error | Read the returned log. Remove duplicate headers and match varying names, types and precision across stages. |
| A reload succeeds but everything changes | The bridge replaced the general program. Restart before evaluating built-in variants. |
| One object changes when another appears | Compare batch keys, texture bindings and the static and streaming paths. |
| The relief looks inverted | Inspect V orientation after export, mirrored UVs and the slope sign with a known ridge. |
| Moving light stands still | A frozen clock uses `@0`. Use `@1` and enable the sweep in the experimental build. |
| Good on desktop, absent elsewhere | Check the active backend and feature support. Desktop captures establish no TV performance result. |
