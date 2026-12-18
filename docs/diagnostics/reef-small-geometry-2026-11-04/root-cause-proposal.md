# Small faces: root-cause investigation and proposed correction

The reef generator deletes triangles with Blender area below `0.00008` before
export. That threshold is a scene-level workaround, not proof that such faces
are geometrically invalid. `gfx/rendobj3.cc` calculates every face normal on
load; `gfx/face.hpi` computes an unscaled cross product and calls
`Vector3::Normalize`. `math/vector3.hpi` asserts that its length exceeds
`Scalar(0,4)` (4/65536), even though the length of a cross product depends
on triangle area. This causes sufficiently small, non-degenerate faces to be
treated as invalid. On fixed-point builds, cross-product multiplication can
also lose precision before normalization; a floating-point calculation alone
would not address that path.

The precise failing triangles and the effects of fixed-point conversion must be
reproduced through the real exporter and loader. The evidence identifies the
normalization design as a defect; it does not establish that every previously
removed face is recoverable after coordinate quantization, nor that a change
to the global vector normalization contract is safe.

Proposed engine change, subject to Will's explicit permission: implement a
face-specific normal calculation that uses sufficiently wide intermediate
arithmetic and scales before normalization, retaining winding and the existing
packed-normal format. Give genuinely degenerate faces a deterministic safe
fallback instead of an assertion. Do not change global `Vector3::Normalize`.
Exercise fixed-point and floating-point paths, very small valid triangles,
degenerates, ordinary meshes and animated normals. Rebuild both reef styles
without the area-based deletion, check their exported faces, and verify on the
Pixel through the coordinator. Restore earlier model details where the only
reason for changing them was this workaround; keep intentional visual
refinements separately. Update the catalogue with honest before/after
renderings and validation results.
