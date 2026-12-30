# How to add and test a World Foundry shader

**Start with the smallest part of the scene that needs to change.** For raised paint on the café, select its plaster faces. For a wash across the whole village, start with the camera. A glowing lantern needs a luminous material and a light if it should illuminate the path.

| What should change? | Where to start | Working example |
|---|---|---|
| Certain faces of a mesh | [Blender material slots](#choose-a-material) | [Midnight Painters café](#paint-a-wall-in-midnight-painters) |
| One copy of a shared model | Per-actor [lighting controls](lighting.md#choose-the-mailbox-scope) | Scale the wick emission on one lantern without editing the shared material |
| All lit solid surfaces | Existing standard shader and level-wide fill | [Pier Boogie](../plans/2026-12-20-pier-boogie-zero-textures.md) keeps `STND` and uses hemisphere fill |
| A view of the 3D world | [Camera style](#camera-styles-and-watercolor) | Aquarium absorption, caustics and lighting bands |
| Light spilling across surfaces or pixels | [Scene lighting](#author-lighting-in-blender) | Færy Garden point lights, baked light and bloom |
| A new program or input | [Built-in integration checklist](#integrate-a-built-in-shader) | Trace `IMPA` from the registry through both geometry paths |

For a quick experiment, [replace the general GL program](#try-a-uv-diagnostic-in-five-minutes). To change just the painted surfaces, use [scoped desktop reload](#verify-material-shaders-on-desktop-gl). The latter currently accepts **only `IMPA`**. A four-character code alone does not make a program reloadable.

<a id="choose-a-material"></a>

## Choose a material

With the [Blender add-on](../../wftools/wf_blender/) enabled, select the mesh and open **Material Properties → World Foundry Shader**. Separate faces with different effects into different slots. The [registry](../../wftools/wf_blender/material_shaders.py) and [panel](../../wftools/wf_blender/panels.py) define these choices.

| Choice | Required inputs | Useful control |
|---|---|---|
| Cel · `CELB` | Lit rigid material with smooth normals | [Anime boxfish](#cel-shading) |
| Standard · `STND` | Ordinary colour or texture | Leave the dial here while testing the wall |
| Watercolor wash · `WCOL` | Camera with **Watercolor** enabled, colour or texture | Use on bark, clothing and broad painted surfaces |
| Watercolor fine line · `WLIN` | Same camera, smaller details | Uses 28% of the current wash for feathers and fine marks |
| Impasto · `IMPA` | Opaque lit base texture, usable UVs and a linear relief map | Strength zero gives the ordinary surface |
| Painted sky · `SKYI` | Opaque prelit textured mesh matte with a companion slope and star map | Zero relief keeps the sky palette and stars. Select **Prelit** to bypass the program |
| Metal · `METL` | Opaque lit colour or texture, cut-out or not, and a settings object with the Metal and Highlights sheets | [Highlights that stay toward the light](#metal). Ordinary until a setting picks a shader |
| Emission · `EMIS` | Luminous slot and emission power | Zero power removes the contribution to emission. The base material remains visible |
| Lightmap · `LMAP` | Opaque lit diffuse texture, second UV layer and irradiance map | Compare the same camera with **Baked light** off and on |
| Water reflection · `WATR` | Water faces and an active scene lighting pass with reflection | Switch **Reflection** independently of water visibility |

These choices describe material data. Several share a renderer program. The scene lighting pass handles `EMIS`, `LMAP` and `WATR` together. In modern GL it takes precedence over paint programs while active. Check an actual draw before relying on a combination. A single slot holds one choice.

<a id="paint-a-wall-in-midnight-painters"></a>

## Paint a wall in Midnight Painters

In [The Midnight Painters](../../wflevels/midnight_painters/README.md#selective-impasto), only the yellow plaster on `Square1` should catch raised highlights. Keep its diffuse texture, UVs and neighbouring dial unchanged. Follow the same steps for any opaque painted wall.

1. Duplicate the lit base material. Assign the copy to the plaster faces. Keep transparent, prelit, repeating, indexed, palette, modulated and cutout faces out of the slot.
2. Bake `ridge.tga` in **Non-Color** mode. The [relief generator](../../wflevels/midnight_painters/relief.py) stores the U and V slopes in red and green, with neutral 128 and scale 120. Blue weights gloss. This map stores data, so applying a display transfer curve changes the normals.
   A flat texel with no gloss has raw RGB (128, 128, 0) <span aria-hidden="true" style="display:inline-block;width:3em;height:1em;background:#808000;border:1px solid #0005"></span>.
3. Choose **Impasto** and set the relief filename. The [level generator](../../wflevels/midnight_painters/generate.py) performs the equivalent operation below. Here `paint` is the lit base material, `obj` is the mesh object and `plaster_faces` contains the polygon indices to change.

```python
plaster = paint.copy()
plaster.name = "Café plaster"
plaster.wf_shader_picker = "IMPA"
plaster.wf_relief = "ridge.tga"
plaster.wf_STRN = 0.35
plaster.wf_GLOS = 0.07
plaster.wf_RGHN = 0.90
obj.data.materials.append(plaster)
slot = len(obj.data.materials) - 1
for face_index in plaster_faces:
    obj.data.polygons[face_index].material_index = slot
```

4. Export and cook the level. Verify the companion made it into the texture page, then [inspect the slot](#read-a-material-by-fourcc). The café uses the same program as haystacks at 80% and selected cypresses at 51%. Each keeps its own authored settings.
5. [Compare a fixed view](#check-impasto-in-the-shipping-renderer) at 0%, 100% and 0% surface relief. Only the selected materials should change. With the camera moving, watch the plaster at a distance for shimmer and inspect mirrored UVs for reversed highlights.

The Blender viewport previews the base art. Judge the relief in the engine. Impasto perturbs the lighting within a silhouette. A gap in the straw or a jagged outline still needs geometry work.

<a id="try-a-uv-diagnostic-in-five-minutes"></a>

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

**Check the result.** Look for `shader_reloaded` and a coloured scene. At U = V = 0.5 the raw output is RGB (0.5, 0.5, 0.22) <span aria-hidden="true" style="display:inline-block;width:3em;height:1em;background:#808038;border:1px solid #0005"></span> before display conversion. UVs on a packed page may cover only a narrow colour range. To magnify them, change `fract(uv)` to `fract(uv * 16.0)` and send the pair again.

**Test recovery.** Replace `0.22` with an undefined name such as `missingBlue` and resend. Expect a compiler log and the last working image. The bridge swaps programs only after a successful compile and link. A successful custom reload disables the built-in specializations, including built-in Impasto. **Close and relaunch the preview** to restore the built-ins. Disconnecting the client leaves the replacement active.

See [the bridge implementation](../../engine/stubs/debug_server.cc), [Python client](../../tests/debug_bridge_client.py) and [reload regression tests](../../tests/test_phase_b.py).

<a id="check-impasto-in-the-shipping-renderer"></a>

## Check impasto in the shipping renderer

Desktop GL, Android GLES 3 and WebGL 2 share the built-in `IMPA` and `SKYI` sources. Metal has matching MSL variants. The [deployment record](../diagnostics/midnight-painters-2026-12-20/deployment.md) distinguishes physical devices from SwiftShader and Simulator checks. Live controls work independently of desktop shader source reload.

In The Midnight Painters, choose Still and Day. Switch **Surface relief** between 100 and 0. Watch the yellow café plaster while the dial and sky remain unchanged. The director writes a multiplier to mailbox 578. The renderer applies it only to `IMPA` before recording a draw. A value of 100 preserves each material’s own strength. Zero uses the ordinary program.

<a id="try-the-painted-sky"></a>

## Try the painted sky

Run `wflevels/midnight_painters/run.sh` with the [current desktop build](../../wflevels/midnight_painters/README.md). In Level Settings select Still, then Night. Switch Painted sky between Prelit and Impasto. Vary Sky relief and toggle Night stars. Choose Day to check that stars and their halos disappear completely.

The `SKYI` material uses an opaque prelit mesh matte. Its `RLF ` companion packs slopes in red and green and a star mask in blue. The material strength scales the live relief control. The Midnight Painters director writes effective hours, relief and star weight into mailboxes 573–575. The engine indicates support in 576. The prelit layers use the same camera-centred geometry and independent night timing. The scoped reload example below applies to `IMPA` only.

Metal uses the same slope maps, material values and time palette. Its separate MSL variants bind a companion texture and three parameter vectors at fragment index 2. Run `python3 -m pytest -q tests/test_metal_style_variants.py` on a Mac with the macOS and iPhoneOS Metal tools to compile both variants. Compare the shipping engine at the same camera poses before signing off Apple rendering.

<a id="compare-the-mainline-controls"></a>

## Compare the mainline controls

Use a matching engine and freshly exported level. From the checkout root, run the build commands in the [level README](../../wflevels/midnight_painters/README.md#run-from-the-repository-root), then launch the fixed view.

```sh
WF_WALL_CLOCK=2026-12-20T10:08:00@0 bash wflevels/midnight_painters/run.sh \
  '--property=MidnightPaintersSettings.Camera motion=1' \
  '--property=MidnightPaintersSettings.Time of day=2' \
  '--property=MidnightPaintersSettings.Surface relief=100' \
  '--property=MidnightPaintersSettings.Sun bearing=58'
```

**Sun bearing** defaults to 58°. For a moving highlight use `@1` and enable **Sweep light**. Match the bearing when comparing flat and raised surfaces. For a more detailed view see the [original comparison gallery](../investigations/impasto/index.html). Its experimental slider labels differ from the current [settings schema](../../wfsource/source/oas/midnightpainterssettings.oas).

<a id="where-the-live-controls-go"></a>

### Where the live controls go

The [director](../../wflevels/midnight_painters/director.py) writes global user mailboxes 573–575 for sky time, relief and stars, and 578 for surface strength. The engine supplies capability 576. At 50% surface relief, the café's authored 0.35 becomes 0.175. [The backend wrapper](../../wfsource/source/gfx/glpipeline/backend_factory.cc) records that effective strength once.

These mailbox numbers are level conventions. [Level setup](../../wfsource/source/game/level.cc) checks `MidnightPaintersSettings` for paint controls and `MondriaanSettings` for fill at 579. In another level ordinary surface relief defaults to a multiplier of one and fill defaults to zero. For a reusable new control, specify who owns it, how the director selects it and how the next level resets it. See [system and actor mailbox scopes](lighting.md#choose-the-mailbox-scope).

<a id="author-lighting-in-blender"></a>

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

The bake stores linear RGB with <span aria-hidden="true" style="display:inline-block;width:3em;height:1em;background:#bcbcbc;border:1px solid #0005"></span> 0.5 per channel as the neutral multiplier, a padded 1024 × 512 atlas, and a JSON record of the geometry and image hashes. The regular build checks those hashes and packages the texture. Optional houses, faeries and moving props stay outside this bake.

Use **Lighting view** in Færy Garden to inspect 0 final, 1 emission, 2 filtered bloom or 3 local lighting. Set **Scene bloom** off to isolate authored emitters. Change **Exposure** separately from **Bloom intensity** and **Bloom radius**. A point light or an `EMIS` slot activates scene lighting automatically. The optional `scenelighting.inc` group supplies shared image controls. Færy Garden and Under the Beech use this path.

The [lighting HOWTO](lighting.md) shows which parts belong to the slot, the mesh instance, the Point and the view. Its seven captures compare independent switches on two copies of one shared mesh. See [scripted light controls](../reference/scripted-light-controls.md) for exact mailbox names and ranges.

For a portable lantern, give the wick an `EMIS` slot and keep the cage opaque. Attach the Light OAD to a native Blender Point. Set its colour, energy and custom distance in Blender. The exporter divides energy by 4π and uses seven world units when custom distance is off. Parent the point to the carrying actor or set **Linked light** on that actor. If you use both, they must identify the same owner. Bone parenting is unsupported. One primary point can use a **Light blocker** actor’s bounding box. Up to eight more active points can illuminate nearby receivers.

Use **Emission scale** on the mesh actor to control its luminous slots. Set **Receive local light** off on a dial that must remain legible. The script mailboxes `EMISSION_SCALE` and `RECEIVE_LOCAL_LIGHT` affect only that instance. Write `POINT_POWER`, `POINT_RANGE` and `POINT_SHADOW` on the light itself. To extinguish the entire lantern, set both emission scale and point power to zero.

See the [desktop lighting examples](../plans/2026-12-22-gnome-cuckoo-village.md#one-lighting-system-for-any-level). The [lighting review](../diagnostics/faery-garden-2026-12-21/README.md) shows the resulting desktop views.

<a id="read-a-material-by-fourcc"></a>

## Read a material by FOURCC

The [material contract](../plans/2026-12-20-material-shaders.md) uses a FOURCC, a four-byte ASCII code, to identify a shader and each of its inputs. The unscoped diagnostic above replaces the general GL program. The scoped command below targets the impasto program.

In Blender, open **Material Properties → World Foundry Shader** on a lit, opaque, textured wall. Choose **Impasto** and enter the relief filename. The model stores `IMPA`. A second wall can use the same shader with a lower strength.

| Blender control | FOURCC | What to check in the exported material |
|---|---|---|
| Shader | `IMPA` | The shader chunk for this material slot |
| Base colour | `DIFF` | Inherited from `MATL`. No separate `DIFF` child is written |
| Relief texture | `'RLF '` | A separate relief map. The fourth byte is a space. |
| Strength | `STRN` | Default 0.60 before 16.16 encoding |
| Gloss | `GLOS` | Default 30% sets the reflected intensity |
| Roughness | `RGHN` | Default 80% spreads the highlight |

**When inspecting an IFF dump**, match the children of `MSHD` to `MATL` slots in order. Two adjacent `IMPA` chunks can represent different materials. Within each slot, look up the inputs by tag. An empty `STND` chunk selects ordinary shading. If all slots are ordinary, the exporter omits `MSHD`.

The companion name in `RLF ` occupies 256 bytes, including a terminating zero and padding. For `LMAP` this is the irradiance filename. For paint it identifies the slope map. The paint scalars use unsigned 16.16 values in the range 0–1. `EMIS` uses one `ESTR` value in the range 0–16. `WATR` has an empty body.

**When targeting a reload**, the scoped command takes `IMPA`. It updates every material using that shader. To adjust just one wall, change that material's `STRN` value. Preserve all four bytes when copying a code, especially the trailing space in `"RLF "`.

<a id="verify-material-shaders-on-desktop-gl"></a>

## Verify material shaders on desktop GL

Use Linux, Blender 5, Pillow and a matching desktop build. The fixture script runs on the host and needs the Blender add-on and release level tools, including Textile. Run from the checkout root. **Rebuild Midnight Painters after settings schema changes.** The director embeds numeric property IDs. An older export can read the wrong field even when the level loads. The fixture copies the built level to `build-docker/shader-test/` and replaces only the copy’s road mesh. Its companion is `test_ridge.tga` so the village keeps its own `ridge.tga`.

```sh
scripts/in-linux-container.sh scripts/build-wf-game-container.sh
WF_ROTATION_TIMER=1 bash wflevels/midnight_painters/build.sh
bash tests/build_material_shader_fixture.sh
scripts/in-linux-container.sh xvfb-run -a -s "-screen 0 1280x720x24" python3 tests/material_shader_gl.py /build/wf-game/src/engine/wf_game
```

On a host with the release level tools, Blender add-on and a matching native desktop build, use `WF_LEVEL_BUILD_HOST=1 WF_ROTATION_TIMER=1 bash wflevels/midnight_painters/build.sh`, then `bash tests/build_material_shader_fixture.sh` and `python3 tests/material_shader_gl.py "$PWD/engine/wf_game"` under a working GL display.

The [Blender fixture](../../tests/material_shader_fixture.py) puts six slots on one mesh. Its base texture is 64 × 64 and its relief map is 128 × 128. Supply linear data in the relief map. Red and green encode U and V slopes with neutral 128 and scale 120. Blue masks the highlights. The shader derives the tangent directions from UVs and fades relief at a distance. Use ordinary shading for transparent, palette, repeating or prelit surfaces.

| Panel from left | Built-in result | Scoped diagnostic |
|---|---|---|
| 1 | Standard reference | Unchanged |
| 2 and 3 | Identical raised paint in two distinct slots | Both turn green |
| 4 | Mirrored UVs and a sharper highlight | Turns green |
| 5 | Constant UVs give no usable tangent, so it matches panel 1 | Still an active Impasto slot, turns green |
| 6 | Zero strength matches panel 1 | Unchanged |

| Built-in Impasto | Scoped replacement |
|---|---|
| ![Six panels with relief on panels two through four](shaders/static-before.png) | ![Green diagnostic on the four middle panels only](shaders/static-green.png) |

The [live test](../../tests/material_shader_gl.py) compares panel interiors in static and streamed draws. Inspect `static-before.png`, `static-green.png`, `static-after-error.png` and `static-reset.png` in the test directory. The four middle panels turn green. Invalid replacements leave them green. Reset restores the original shading. Insert `env WF_STATIC_MESH_TEST=loss:9` before `python3` in the final command to exercise simulated resource loss.

To try the scoped diagnostic on the running village, start a **fresh process** with the debug port from the UV example. Leave the general program untouched. From the checkout root run the following script. It uses the exact source pair tested above.

```sh
PYTHONPATH=tests python3 - <<'PY'
from debug_bridge_client import BridgeClient
from material_shader_gl import VS, FS

client = BridgeClient(port=18941, timeout=30)
try:
    reply = client.material_shader("IMPA", "preview-1", VS, FS)
    if reply["op"] != "shader_reloaded":
        raise SystemExit(reply)
    import time
    time.sleep(10)  # Inspect the painted surfaces before automatic reset.
finally:
    try:
        print(client.material_shader("IMPA", "restore-1"))
    finally:
        client.close()
PY
```

The linked program must keep `u_mvp` (mat4), `u_impasto` (vec3), `u_reliefUV` (vec4), `u_tex` and `u_relief` (both sampler2D) active. The three impasto components are strength, gloss and roughness.

<a id="integrate-a-built-in-shader"></a>

## Integrate a built-in shader

**Discuss and obtain approval before editing engine code.** Describe which surfaces or views should change, where their inputs come from, how to turn the effect off and what an unsupported renderer should draw. Start with one scene containing an ordinary reference beside the affected surface.

<a id="follow-a-material-from-blender-to-the-gpu"></a>

### Follow a material from Blender to the GPU

Trace `IMPA` through these steps when adding a surface shader. A registration in Blender alone gives you a selector without a working export or draw.

1. **Define the contract.** In [material_shaders.py](../../wftools/wf_blender/material_shaders.py) choose a unique four-byte printable ASCII identifier. Specify input tags, defaults, units, ranges and legal surfaces. Update `encode`, `decode` and validation together. The relief controls are shared by `IMPA` and `SKYI`, so adding a field to `CONTROLS` changes both. After approval regenerate [shader_codes.h](../../wfsource/source/gfx/shader_codes.h) with `python3 wftools/wf_blender/material_shaders.py` and review the diff.
2. **Expose the inputs.** In [panels.py](../../wftools/wf_blender/panels.py) register the material properties, show relevant fields and explain missing inputs. In [export_level.py](../../wftools/wf_blender/export_level.py) cover packed images, UV seams and import. Export two slots with different strengths and one ordinary slot. Reopen the exported mesh and compare all three.
3. **Pack the assets.** [Textile](../../wftools/textile-rs/src/texture.rs) reads the material records independently. Teach `companion_maps` to recognise the code even if the shader needs no secondary texture. Verify the base and companion filenames in the cooked page mappings. Different map sizes expose accidental reuse of the base rectangle.
4. **Load and validate.** [shader_slots.h](../../wfsource/source/gfx/shader_slots.h) validates the assignment before [rendobj3.cc](../../wfsource/source/gfx/rendobj3.cc) resolves textures. Reject missing or extra slots, malformed lengths, invalid input combinations and out-of-range values. A malformed assignment falls back as a unit. A valid assignment with one incompatible surface can leave just that slot ordinary.
5. **Bind per draw.** Extend [Binding and its equality check](../../wfsource/source/gfx/material_shader.h) for new state. Keep the base material on the model. Apply actor-specific scaling in [InstanceShader](../../wfsource/source/gfx/rendobj3.hp). Submit the binding through [streamed faces](../../wfsource/source/gfx/glpipeline/rendobj3.cc) and [static geometry](../../wfsource/source/gfx/glpipeline/static_mesh.cc). The [wrapper](../../wfsource/source/gfx/glpipeline/backend_factory.cc) must preserve effective values for queued draws and replay. Change one input and check its neighbour.
6. **Select and execute.** In [modern GL](../../wfsource/source/gfx/glpipeline/backend_modern.cc) follow `kVS`, `kFS`, `LinkBuiltinProgram`, `FetchUniformLocations` and `Flush`. Define eligibility, program precedence, sampler units, UV transforms, resource recreation and cleanup. Mirror the contract in [Metal](../../wfsource/source/gfx/metal/backend_metal.mm). For scoped reload add program selection, validation, rollback and reset. The [bridge](../../engine/stubs/debug_server.cc) transports the request.
7. **Prove fallback.** Keep ordinary geometry visible. The [shared backend](../../wfsource/source/gfx/renderer_backend.hp) reports each unsupported active code once per renderer. Compare a forced unsupported draw with the same ordinary surface under identical lighting. Include repeated frames, both geometry paths, an off state and a level switch. See the [Impasto fallback comparison](../plans/2026-12-20-material-shaders.md).

<a id="camera-styles-and-watercolor"></a>

### Camera styles and Watercolor

In [Under the Beech](../../wflevels/gnome_cuckoo_village/generate.py), choose **Camera → Tree** and increase **Watercolor → Wash** from 0 to 100. The bark and branches should change while the dial and hands stay crisp. Choose **Lantern** or **Underground** in the evening. Switch **Bloom** off, try the corresponding light switch, then restore both. This separates painted spill from the halo.

1. Enable **Watercolor** on the [Camera actor](../../wfsource/source/oas/camera.oas). A camera without this field starts in Standard. An enabled camera uses full wash unless a live setting overrides it.
2. In Blender select **Material Properties → World Foundry Shader**. Choose **Watercolor wash** or **Watercolor fine line**. Keep **Standard** on the dial, **Emission** on the wick and a single sky treatment. Each slot has one code. The same material can use a solid colour or a texture. No companion map is required.
3. Rebuild the level with the updated Textile tool. The exporter stores empty `WCOL` and `WLIN` chunks in slot order. The renderer carries this choice with the draw through both mesh paths.
4. Include [watercolor.inc](../../wfsource/source/oas/watercolor.inc) once in the level’s settings holder, before `@include global_settings.inc`. Regenerate the OAD and headers, rebuild the level and refresh phone capabilities when shipping a menu. Keep one holder per level. See [Walden](../../wfsource/source/oas/waldensettings.oas) and [Beech](../../wfsource/source/oas/beechsettings.oas) for two different layouts.
5. [Level](../../wfsource/source/game/level.cc) reads the **Watercolor** group by field key after launch overrides and on live edits. No per-level Watercolor binding or offsets are needed. Use the four shared integer sliders together. Incomplete or duplicate fields in the sheet leave the camera unchanged. With no sheet the camera keeps its authored strength. Setting Wash to zero is the explicit Standard comparison.

**Comparing Phong and Watercolor** · The [instance binding](../../wfsource/source/gfx/rendobj3.hp) applies the actor’s Phong switch to lit Standard slots with normals. A WCOL slot at zero Wash still carries WCOL. For all three treatments, [Mirror Cove](../../wflevels/walden_pond/generate.py) builds matching Standard and painted variants from one surface. Its director selects the Standard pair at zero Wash, then replaces it with the painted pair above zero. Only one pair is visible. Budget both models in memory. If you only need Flat and Watercolor, keep one painted slot.

**Verify the material** · Freeze the camera, light and clock. Compare 0, 25 and 100% Wash. Try 30% Granulation, 20% Edge pigment and zero Paper tooth to isolate grain. Check that bark changes and the Standard dial stays identical. Fine line scales that same wash by 0.28, so the middle sample is 7%. Check a live edit, reset and re-entry. If everything looks identical, check the running binary, Camera flag, exported slot and effective wash in that order.

| Live setting | Default | What to check |
|---|---:|---|
| Wash | 0% | Overall blend. Zero selects Standard. |
| Granulation | 70% | Broad pools and fine flecks stay on rigid surfaces during camera motion. |
| Edge pigment | 60% | Broken accents on surfaces seen at a grazing angle. |
| Paper tooth | 45% | Subtle grain fixed to the render target. |

The [shared forward shader](../../wfsource/source/gfx/watercolor.inc) works in linear light after local illumination. The ordinary pass uses the same square and square-root transfer as scene lighting. Alpha and the separate bloom source remain untouched. The wash adds no render targets. Its procedural pigment uses model coordinates, so a bending mesh can shift through the grain. Edge pigment follows face angle. There is no depth outline, custom edge map or fluid simulation.

The renderer selects the camera before choosing lighting targets. WATERCOLOR and underwater lighting can run with scene lights. Cel bands apply only to participating surfaces. Keep water and bands off for the [lantern comparison](../plans/2026-12-22-cel-and-watercolor.md#watercolor).

#### Underwater lighting

Set the camera’s WaterAbsorbR, WaterAbsorbG and WaterAbsorbB per world unit. Choose a fog colour for the distant water. CausticScale is a positive cell size in world units and CausticStrength adds light to upward-facing surfaces. Keep all coefficients nonnegative. On cameras without live overrides these values drive the effect directly.

For live controls, follow [Sea Stars](../../wfsource/source/oas/seastarssettings.oas). Include the shared underwater fields and diagnostics in the level settings schema. Use [ApplyUnderwater](../../wfsource/source/game/underwater.hp) on first update and on edits. It takes the absorption coefficients from the original camera each time. Live web strength and cell size are absolute, so choose defaults that match the intended scene. Rebuild the schema, level, Dream variant and phone capabilities together.

* Off uses ordinary fog. Light computes transmission at vertices. Balanced adds the web. Fine computes transmission per pixel. Zero absorption restores ordinary fog in normal play.
* Sea Stars starts on Balanced. Its Surface switch selects Flat, Phong or Cel for the rigid rocks. The moving stars retain their existing shading. Thai Reef starts on Light. Anime shares those controls and has zero authored absorption, so multiplying its coefficients still gives zero.
* Enable Diagnostic override for independent Linear fog, Test absorption and Test caustics switches. All three start off. Animate light freezes only the projected pattern. Use a fixed seed, camera and population for comparisons. Check the effective values in the engine’s `water-profile` log with `--frame-profile`.
* [Shared shader math](../../wfsource/source/gfx/underwater.inc) projects the pattern in world space and applies transmission once in linear light. Emissive materials skip web reception. A combined scene program failure falls back to dry scene lighting. See the [test matrix](../plans/2026-12-22-underwater-lighting.html#controls).

[Compare the captured views](shaders/watercolor/index.html) or reproduce them on a desktop GL display with a Debug build.

```sh
python3 tests/verify_watercolor.py --out /tmp/wf-watercolor
```

## Cel shading

Choose Cel bands on the lit material slot and export unit corner normals through `wf_normal` into `NORM`. Smooth across UV seams on the same curved surface. Split hard edges and exclude reversed outlines. Use rigid receivers until shading normals follow deformation. Prelit materials and meshes without the normal stream retain their existing lighting.

For a shared Standard mesh, set the actor mailbox `INDEXOF_PHONG` to 0 for face lighting, 1 for diffuse Phong or 2 for Cel. [Baseline](../../wflevels/baseline/README.md) compares these modes using identical geometry.

**Cel bands** sets the directional response. Zero gives continuous lighting, one gives one diffuse tone and 2–16 select stepped ramps. The [shader](../../wfsource/source/gfx/cel.inc) uses pixel derivatives before alpha discard to soften each threshold. It leaves ambient fill, markings and transparency continuous.

In Sea Stars choose **Surface → Cel** and enable caustics. **Cel lighting → Before ramp** lets the web push the first sun across a threshold. **After ramp** keeps the web continuous over the bands. Compare with the motion frozen. [Thai Reef Anime](../plans/2026-12-22-cel-and-watercolor.md#reef) demonstrates a single participating material.


<a id="verify-the-change"></a>

### Verify the change

Run these checks from the checkout root. Use a desktop GL display for GLX, Chrome with Playwright for WebGL 2, and a Mac with Apple Metal tools for native shader compilation.

```sh
python3 -m pytest -q -rs tests/test_material_shaders.py tests/test_style_shader_compile.py tests/test_shader_varyings.py \
  tests/test_impasto_webgl.py tests/test_metal_style_variants.py
cargo test --offline --manifest-path wftools/textile-rs/Cargo.toml pack_lightmap_alongside_emission_and_water
```

- [Material tests](../../tests/test_material_shaders.py) cover the generated header, both readers, malformed records, Blender UV2 round trips and headless fallback. Add positive and negative cases for each new code.
- Extend the [GL and GLES variant list](../../tests/test_style_shader_compile.py) and [Metal checks](../../tests/test_metal_style_variants.py). The [WebGL test](../../tests/test_impasto_webgl.py) draws paint and sky under SwiftShader and restores the context. Add the new program explicitly. A skipped compiler or software renderer leaves hardware verification open.
- Compare matched captures on desktop GL, Android GLES, WebGL 2 and Metal. Check a moving camera, cutouts, deformed meshes, pause and resume, and switching levels. For shared TVs use the [coordinator](../device-coordinator.md).
- Give each independent performance comparison a live control. Hold the camera, lighting, resolution and scene counts fixed, show FPS and record complete off → on → off windows. Restore normal defaults afterwards.

<a id="keep-the-shader-contract-intact"></a>

### Keep the shader contract intact

- Desktop GL injects GLSL 330 core. Android GLES and WebGL 2 inject GLSL ES 300 with high precision for floats and integers. Omit `#version` in bridge sources.
- **Keep every program within 15 varying vectors.** OpenGL ES 3 and WebGL2 promise no more, and a program that does not link stops the engine. Desktop drivers allow 32, so linking there proves nothing. Run `python3 tests/test_shader_varyings.py` for the count of each kind; its test fails above 15. A `vec3` or `vec4` takes a whole vector for each array element, two `vec2` share one, and a `float` fits beside a `vec3`.
- The built-in vertex locations are 0 position, 1 colour, 2 UV, 3 normal, 4 opacity, 5 dark palette, 6 light palette and, in the scene variant, 7 UV2. Read the current declarations in `kVS` before copying an example. The compact mesh path decodes normals before lighting.
- Flat lighting uses one normal per face. For per-pixel diffuse lighting on a rigid, lit Standard mesh, export unit corner normals with Blender’s `wf_normal` attribute and write 1 to the actor’s `INDEXOF_PHONG` mailbox. Write 0 to restore Flat. Missing `NORM` data leaves face lighting in place. See the [Baseline example](../../wflevels/baseline/README.md#flat-and-phong-teapots).
- Measure static and streaming paths separately. Static draws reuse uploaded normals. Streaming unpacks them each frame. Compare [FPS, CPU and GPU](../plans/2026-12-22-phong.html#cost) on matched geometry and report both Flat controls. A change smaller than the drift between controls needs another run. On Android use the [Cast1 procedure](../../wflevels/baseline/README.md#cpu-and-gpu-profiling-on-cast1) to check valid GPU sample counts and compare [three release runs](../plans/2026-12-22-phong.html#cast1).
- Keep light vectors and normals in the same space. Perturb the normal before fog and preserve opacity, palette handling and cutouts. Never sample a relief map for an unrelated material.
- The bridge binds uniforms the backend knows about. A new sampler or slider needs host-side binding. Use a constant for a first diagnostic.
- For a level setting, follow the existing OAS registration and generated header/schema workflow. Expose each independently tested feature live. Hold camera and lighting steady for comparisons.

<a id="troubleshooting"></a>

### Troubleshooting

| Symptom | Check first |
|---|---|
| The panel screenshot still shows the previous shader | The bridge confirms the program swap before the display catches up. Allow queued frames to finish before comparing pixels. |
| Relief is barely visible even at 100% | Rebuild the level and engine from matching schemas. Check that the director writes 1 to global user mailbox 578 in Midnight Painters. |
| No response | Verify the localhost port, both nonempty sources, and a running render loop. |
| Compilation or link error | Read the returned log. Remove duplicate headers and match varying names, types and precision across stages. |
| Links on the desktop, stops at launch on a TV or phone | Count the varyings with `tests/test_shader_varyings.py`. The log gives the device's own limit at startup: `modern backend: N varying vectors`. |
| A reload succeeds but everything changes | The bridge replaced the general program. Restart before evaluating built-in variants. |
| One object changes when another appears | Compare batch keys, texture bindings and the static and streaming paths. |
| The relief looks inverted | Inspect V orientation after export, mirrored UVs and the slope sign with a known ridge. |
| Moving light stands still | A frozen clock uses `@0`. Use `@1` and enable **Sweep light** in Midnight Painters. |
| Good on desktop, absent elsewhere | Check the active backend and feature support. Desktop captures establish no TV performance result. |

<a id="metal"></a>

## Metal

`METL` adds the highlight an ordinary material lacks. The [Triple-axis Tourbillon](../../wflevels/triple_axis_tourbillon/README.md) uses it, [your level can too](#use-the-runtime-lights-in-your-level), and the [lighting study](../plans/2026-12-25-tourbillon-runtime-lighting.md) says why.

| Model | What it looks like | Use it for |
|---|---|---|
| Blinn-Phong | A round spot with a soft edge | Polished balls, pins and caps |
| GGX | A tighter spot with a long faint tail | The same, more like real metal |
| Brushed | GGX stretched across the grain | Flat rings, wheels, sunburst dials |

**A flat face has one direction, so a round highlight lights all of it at once, then none of it.** Brushed is the one that shows on a flat ring: a bright wedge that slides round as the ring turns.

### What the material stores

| Field | Code | Values |
|---|---|---|
| Shine | `STRN` | 0 to 1, multiplied by the level's highlight strength. Leather and enamel want less than brass |
| Group of parts | `GRUP` | 0 to 3. The level's settings pick a shader for each group |
| Other pictures | `ALT1`, `ALT2` | Two more pictures of the same tile, the same size and on the same page |
| Relief | `RLF` | A picture of the tile's slopes, the same size and on the same page. The level's *Relief* setting turns it on |

- **Which way the metal is brushed belongs to the mesh, not the material.** Give each corner a direction in a `wf_grain` corner attribute (a vector in the part's own space). The exporter folds it into `UV2`, where a lightmap's coordinates would go, so a mesh has one or the other. Corners without a direction shine round.
- **On a ring, make the grain follow the circle,** not each facet's long side: that turns at every facet, and the wedge shows the steps.
- **The other pictures are drawn by moving the texture coordinates.** `ALTX` in `textile.flags` keeps them right of that column, so the ordinary pictures keep their places and the default look does not change by a pixel.
- **A relief picture holds slopes measured from the grain,** not from the picture: red along it, green across it (128 is flat, 120 is a slope of 1), blue how shiny the spot is (248 is full). [`along_grain`](../../wftools/wf_blender/relief.py) turns an ordinary relief picture into one. The shader already has the grain's direction, so relief costs one more texture read and no extra vectors.
- **Textile keeps reliefs away from colours.** With `ALTX` set they go in free space below the ordinary pictures, each with a border and a blank ring. Side by side, slopes blended into the metal as stray pink pixels.
- **Relief needs a highlight shader** (Blinn-Phong, GGX or Brushed) on that group. It fades out as its texels shrink below a pixel, so it does not sparkle.
- **Give round parts smooth normals** (`wf_normal`). The ordinary look still uses each face's own; the highlights, Phong and Cel use the smooth ones.

### Reflections

The level's *Reflections* setting mirrors each lamp as a wide soft pool in the metal's own colour, whatever the highlight's size. It needs no picture and nothing in the material. Relief and reflections both shade a pixel at a price, so metal that uses either is drawn for depth first and only the front is lit.

### Use the runtime lights in your level

Nothing in the engine knows your level. The [test level](../../tests/runtime_lights/generate.py) does all of this in one short file, and `tests/runtime_lights/run.sh` checks that every light and every row changes its picture.

![A shield and three beads: Brushed and GGX under one lamp; with relief; with relief, reflections and a ring's shadow](shaders/runtime-lights.png)

1. **Give your settings type the rows.** One to four shader rows on a **Metal** sheet, in the order of your groups 0 to 3 and under your own names, then the shared rows:

   ```
   PROPERTY_SHEET_HEADER(Metal,1)
   TYPEENTRYINT32(Shield,,0,6,6,"Plain|Phong|Cel|Watercolor|Blinn-Phong|GGX|Brushed",SHOW_AS_DROPMENU|SHOW_AS_LIVE,"How the shield answers the light")
   TYPEENTRYINT32(Beads,,0,6,5,"Plain|Phong|Cel|Watercolor|Blinn-Phong|GGX|Brushed",SHOW_AS_DROPMENU|SHOW_AS_LIVE,"How the beads answer the light")
   PROPERTY_SHEET_FOOTER
   @include highlights.inc
   ```

   [`highlights.inc`](../../wfsource/source/oas/highlights.inc) brings strength, size, stretch, grain, colour, steadiness, relief, reflections, cel bands and wash. Before it, `@define NO_RELIEF 1` leaves the Relief row out and `@define DEFAULT_REFLECTIONS 100` starts with reflections on.
2. **Make the parts `METL`,** each with its group (`wf_shader`, `wf_GRUP`, `wf_SHIN`).
3. **Give the mesh its corner directions:** `wf_grain` for Brushed, `wf_normal` for Phong, Cel and round parts. Without `wf_normal` those two draw as Plain. In Blender, add all the attributes first and then look each one up: adding one moves the others.
4. **For relief,** make a picture from heights with [`relief.py`](../../wftools/wf_blender/relief.py) (`slopes`, then `along_grain`), name it in `wf_relief`, and set `ALTX` in `textile.flags`.
5. **Light it with a [Lamp in a place](lighting.md#lamps-in-a-place)** or an aimed Directional light. Spot, strip and shadows are fields on the Lamp and need no settings.

**What you leave out costs nothing.** Any Highlights row may be missing and then keeps its default; relief and reflections default to none. [`metal_settings.hp`](../../wfsource/source/game/metal_settings.hp) reads the rows when the level loads and on each edit, with no script. Without a Metal sheet a `METL` material is an ordinary one, and so is a group set to Plain: it resolves to `STND` and uses the same program. A row called **Metal** on that sheet is not a group: it picks between a material's `ALT1` and `ALT2` pictures. A level with a [Watercolor](#camera-styles-and-watercolor) sheet sets the wash there.

**What it costs on a Chromecast HD** (the tourbillon, over one camera lap; the floor is 30 fps):

| | Mean fps | Slowest 20 s |
|---|---|---|
| Painted pictures alone | 41.1 | 35.5 |
| Brushed, one lamp, reflections | 30.0 | 29.95 |
| The same with relief | 29.8 to 30.0 | 29.55 |
| Relief with ring shadows | 28.2 | about 25: too slow |

Three lamps held 30 without reflections; with them they are not measured.

### Before you judge a highlight

- **Leave room for it.** Highlights are added in display space. Where the ambient light and the sun already bring a surface to white, nothing more can show.
- **Aim the sun.** A light with no rotation shines level along +X and rarely reaches a camera in front. The clock's [Lighting sheet](lighting.md#lamps-under-the-viewers-control) does both: choose anything but As painted.
- **Small parts:** *Steady small parts* widens a highlight as texels crowd under a pixel, which stops it flickering.

A [Lamp in a place](lighting.md#lamps-in-a-place) moves its highlight across the metal, and a strip draws it out into a long streak.

GL, GLES and WebGL share the program. Apple Metal reports `METL unavailable for this backend, using STND` once and draws the ordinary surface. So do the passes that do not know `METL`: scene lighting, mirrors, mattes and faded materials.

## Planar reflections

Use this pass for opaque scenery mirrored across one plane in the current room. A pond, a polished floor and a vertical mirror can share it. The separate WATR material produces a light streak. The planar pass renders the selected geometry from a reflected eye.

1. Include [planar_reflection.inc](../../wfsource/source/oas/planar_reflection.inc) in the level settings and regenerate the OAD, header and settings catalogue. The renderer recognizes the group and field by name on any settings actor.
2. Author the surface as an opaque Standard mesh. Keep an ordinary base colour or painted texture. Set up one or more source actors. Two instances of the same mesh may have independent membership. Keep an optional inexpensive reflected copy for Low and unsupported backends.
3. Put [planar_reflection.py](../../wflevels/planar_reflection.py) on the generator import path. Generate the following after assigning actor IDs. Insert its result in the director tick before rendering. Each expression leaves one number on the zForth stack.

```python
from planar_reflection import planar_pass

reflection = planar_pass(
    ids,
    quality=f'{fields["Reflection quality"]} setting',
    plane=(0, 0, 1, 0),
    sources=["WestPier", "EastPier"],
    conditional={"Ferry": f'{fields["Reflect boats"]} setting'},
    receivers=["Canal"],
    proxies=["PaintedPiers"],
)
```

Here the level defines a word named `setting` that reads its settings owner. Gate PaintedPiers off at quality zero. Leave it eligible for all other qualities so the engine can suppress it when the live pass succeeds. Suppress the quality input and the proxy when the receiver is hidden or fully covered. Keep pointers and other foreground details independent.

| Input | Meaning |
|---|---|
| 800 | Quality. Off and Low skip the extra camera. Medium, High and Ultra divide the viewport dimensions by four, two and one |
| 801–804 | Plane coefficients in engine world units. Keep points with `n · p + d >= 0`. A wall at X = 2 facing positive X uses `(1, 0, 0, -2)` |
| 805 | Optional reveal fraction from zero to one |
| 810 + actor ID | Zero excludes. One supplies reflected colour. Two receives it. Three supplies proxy geometry. Four draws a masked surface. Five supplies its fallback |

Reserve these mailbox addresses and keep the tagged actor indices within 1–1090. Keep unrelated scripts out of all actor role cells, including those of untagged actors. Use one role per actor. For an optional reveal surface, provide a textured opaque overlay to `masks`, alternative pieces to `fallback` and a fraction to `coverage`. The red texture channel sets the order of appearance and green sets brightness. Use a stable UV layout and allow for texture quantization. The overlay must pass the depth test in front of the original receiver. See the [Walden generator](../../wflevels/walden_pond/atmosphere.py).

**Scope and checks** · The modern GL pass handles ordinary opaque geometry. It omits blended sources, clips the far side of the plane and draws no nested views. It uses a fixed reflection blend. The separate scene-lighting framebuffer and custom shader replacements currently select the authored fallback. Backends without the pass also keep the proxy. Blender previews the authored geometry and textures. Check the reflected viewpoint, packed mask and live animation in the engine. Compare Low with each live resolution, turn off a single moving source, then hide the receiver and verify the target goes away.
