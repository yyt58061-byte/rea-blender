# Game asset delivery

Clarify engine, units, coordinate convention, target platform, polygon budget, texture resolution and export format when relevant. If unspecified, retain an editable .blend and document assumptions.

- Set a useful origin and apply scale on export copies where appropriate. Keep source modifiers editable.
- Check mesh normals, degenerate faces, unwanted loose geometry and material slots. Inspect UVs for intended texture use.
- Use separate collision meshes only when requested. Keep render geometry and collision naming distinct.
- For deforming assets, test representative poses and inspect weights. For rigid animation, check pivots and hierarchy.
- Export a copy using the target format. Reimport into a separate scene and compare size, orientation, materials and animation. Do not claim engine compatibility without testing in that engine.
- If delivering LODs, compare silhouettes at intended viewing distances. Avoid arbitrary decimation that destroys important forms.

## Source and export copies

Keep the high-detail source, runtime mesh and bake cage distinct. Apply scale on export copies before setting metric bevel widths. Verify the low mesh's triangulation and tangent basis before baking tangent-space normals. Inspect seams and mirrored UVs under the destination renderer.

Use the target engine's normal-map convention and texture compression settings. Record texture dimensions, material slots, triangle counts and LOD thresholds. Run the scene audit on the evaluated export copy. Reimport the exported file when the destination is available.
