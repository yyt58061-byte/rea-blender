# Modeling decisions

| Form | Useful approach | Check |
| --- | --- | --- |
| Hard-surface prop | Mesh profiles, bevel modifier, weighted normals where useful | Edge highlights and intersections |
| Rounded manufactured object | Revolve a profile or use a lathe-like mesh | Smooth curvature and caps |
| Fabric or cables | Curves, bevel depth, controlled resolution | Thickness and bends |
| Organic subject | Sculpt or retopologize an appropriate base | Silhouette, landmarks, deformation |
| Modular environment | Linked mesh instances and reusable materials | Scale, repetition, seams |
| Animated object | Parent parts to meaningful pivots and keyframe transforms | Motion at key poses and between them |

Start with simple geometry. Apply modifiers only when the downstream deliverable requires it. Set origins for intended rotation. Check normals, overlapping surfaces and the evaluated mesh after modifiers. Use clear object and collection names. Keep a clean source scene alongside exports.

For materials, first establish base color, roughness and metallic response. Add texture coordinates and procedural detail only at the scale visible in the render. Use consistent lighting and color management while comparing variations.
