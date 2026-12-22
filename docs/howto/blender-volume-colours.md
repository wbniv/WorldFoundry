# How to read and colour Blender volumes

**Give a colour one meaning across levels.** A designer should be able to
open another scene and immediately recognise where plants may grow, where a
trigger fires and which box encloses the room. Use selection and isolation
to tell neighbouring objects of the same kind apart.

## Try it in Færy Garden

Open [planting.blend](../../wflevels/faery_garden/planting.blend). Use
**Numpad 7** for top view, **Z → Wireframe**, then open the shading popover
and select **Color → Object**. Deselect objects with **Alt+A** to see the
saved colours. Selection and the active object can use Blender's theme colours.

![Top view of 46 saved planting volumes and enlarged details of the pond and two overlapping bank exclusions](blender-volume-colours.svg)

The drawing uses the XY bounds of the saved planting objects. The right-hand
details isolate four objects at a larger scale. Search for their names in the
Outliner, select a pair and press **Numpad /** for Local View. Press it again
to return to the garden.

1. **Different jobs in the same place.** The mint rectangle `pond Include 00`
   allows water lilies. The vermilion circle `pond Exclude 00` reserves space
   inside it. The circle is an ActBoxOR. Its placement tag tells the builder
   what to do with it. Changing the wire colour alone has no effect.
2. **The same job in overlapping places.** Select `banks Exclude 00` and
   `banks Exclude 16`. Their circles overlap and both keep plants out.
   Select each in turn, or toggle one Outliner eye to see the other boundary.
   Restore visibility afterwards. Moving one circle to make the diagram clearer
   would change where the garden grows.

## Follow an active trigger from Blender to the camera

In the same file, select **BenchArrival** in the Outliner and frame it with
**Numpad .**. Switch to front view with **Numpad 1** to see its height.
This amber ActBox sits over the collector’s end of the workbench. Unlike the
46 planting helpers in the map, it has no placement tags and survives the
level build as a runtime trigger.

![Desktop engine at 09:06:51 with the collector and gardener tipping the cup over a seedling](faery-garden-bench.png)

*Færy Garden, Cottage Walk, 09:06:51. The camera moves closer as the cup tips.*

| What to inspect | Value in the garden | What it does |
|---|---|---|
| Centre in metres | (−2.78, −5.00, 1.90) | Places the sensor at the collector’s station. |
| Dimensions in metres | 0.72 × 0.84 × 1.40 | Defines the contact volume. |
| Activated By / Activated By Actor | Actor / `Faery0` | The collector can cue the shot. Other passing residents cannot. |
| MailBox / MailBoxValue | 691 / 1 | Signals arrival through a global user mailbox reserved by this level. |
| ClearOnExit / Mailbox Exit Value | True / 0 | Clears the signal when contact ends. |

The collector enters the box. The camera never needs to enter it. The
[director](../../wflevels/faery_garden/director.py) checks occupancy and the
two-minute errand phase. From second 46 up to second 58, the two moving tours
cut to the bench and push in gently. The cup tips between seconds 48 and 54.
The tour resumes at its current wall-clock position. Still, explicit review
views and clock shows have priority. Flight and Daily activities must be
enabled, with at least two residents.

**Verify the cause.** In a copy of the file move the box well away from the
bench and rebuild with `FAERY_PLACEMENT` pointing to that copy. At 09:06:51
the tour should continue past the cue. Restore the supplied source and rebuild.
Use the [capture recipe](../../wflevels/faery_garden/README.md#camera-trigger)
to check the mailbox and the camera together. If boxes overlap but the
mailbox stays clear, [check for a generated slope](../level-design-troubleshooting.md#a-trigger-overlaps-a-moving-actor-but-its-mailbox-stays-clear).

## Which colour should I use?

The [Blender add-on](../../wftools/wf_blender/export_level.py) sets Object
Color in linear RGB. These sRGB swatches are approximate display equivalents.
The palette is a project convention. The reasoning below explains the choices
and the cases where the colours can be confused.

| Role or fallback | sRGB | Why this colour |
|---|---|---|
| ActBox · amber | <span aria-hidden="true" style="display:block;width:5.5em;height:1.6em;background:#FFA630;border:1px solid #0005;border-radius:4px"></span>`#FFA630` | Marks a place where entering can cause an action. Deselect to distinguish it from Blender’s orange selection. |
| ActBoxOR · sky blue | <span aria-hidden="true" style="display:block;width:5.5em;height:1.6em;background:#3FD3FF;border:1px solid #0005;border-radius:4px"></span>`#3FD3FF` | A cool contrast to amber makes object-reference zones, often used for camera shots, easy to trace beside ordinary triggers. Check the referenced object to confirm the purpose. |
| Room bounds · violet | <span aria-hidden="true" style="display:block;width:5.5em;height:1.6em;background:#CB89FF;border:1px solid #0005;border-radius:4px"></span>`#CB89FF` | Keeps the enclosing boundary distinct from the smaller action and placement volumes inside it. Hide it while dressing the scene. |
| Collision-only proxy · pink | <span aria-hidden="true" style="display:block;width:5.5em;height:1.6em;background:#FF50AA;border:1px solid #0005;border-radius:4px"></span>`#FF50AA` | A bright outline stands out against natural scenery when checking the physical edge of a wall or step. Only assign it to a dedicated invisible proxy. |
| Include · mint | <span aria-hidden="true" style="display:block;width:5.5em;height:1.6em;background:#45F1AA;border:1px solid #0005;border-radius:4px"></span>`#45F1AA` | Marks usable area. The light green is easy to follow against a dark viewport. |
| Exclude · vermilion | <span aria-hidden="true" style="display:block;width:5.5em;height:1.6em;background:#FF6142;border:1px solid #0005;border-radius:4px"></span>`#FF6142` | Marks reserved space. Warm red and cooler mint pair the two placement operations. Keep the operation in the name for anyone who finds the hues hard to distinguish. |

A valid `placement_operation` overrides the ActBox or ActBoxOR default.
Otherwise the add-on uses the schema. It cannot infer what a director does
with a mailbox. An ActBox that cues a camera remains amber. An ActBoxOR
can reference something other than a camera. Use an informative name and
inspect the OAD fields when the distinction matters.

## Would four colours be enough?

For a flat map, neighbouring regions can take different colours. In a level,
five volumes can all contain the same point. Distinguishing every overlapping
pair by hue would already need five colours. Two edges can also coincide
in top view while their boxes sit on different floors.

Keep the saved palette stable. For dense scenes, name objects by family,
operation and number, isolate the relevant collection, then switch between
top and side views. For a temporary comparison of many similar objects,
try **Wireframe → Color → Random**. Blender assigns those colours per object
without guaranteeing different colours for neighbours. Return to **Object**
before saving. Exact overlaps still need isolation in either mode.

## Set up a new scene

Attach the schema through the add-on, or import a level. For generated levels
apply the helper after assigning schemas and placement fields, before saving.
Run the same lines in Blender’s Python console after changing an operation.

```python
import bpy
from wf_blender.export_level import style_level_volumes, style_volume
style_level_volumes(bpy.context.scene.objects)
```

For an invisible collision proxy, call `style_volume(proxy, collision_only=True)`
on that object explicitly. Leave a visible wall with collision in its ordinary
display mode. The helper sets wire display, Object Color and Hide Render.
No transparent material is needed. Blender render visibility and runtime
visibility are separate. Check the exported model type and visibility mailbox.

Before handing the scene to another designer, reopen the saved file, inspect
the outlines, render a clean frame, then rebuild and test each trigger with
its intended actor. See [area placement](area-placement.md) and the
[level-building guide](../level-building.md#blender-volume-colours).
