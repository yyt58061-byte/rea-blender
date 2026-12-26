# Quality gates

Evaluate against the requested deliverable. Record pass, fail or untested for each applicable item and explain exceptions.

| Area | Evidence |
| --- | --- |
| Visual match | Matched-view render, landmark and silhouette comparison, second view for reusable assets |
| Scale | Dimensions in declared units, useful pivot, orientation and intended transforms |
| Geometry | Evaluated triangle count against budget, face orientation, degenerate faces, boundary intent and intersections |
| Shading | Material slots assigned, consistent normals, intended edge highlights under neutral lighting |
| UVs | Required UV set, checker inspection, acceptable overlap and texel density for the target |
| Textures | Required maps, resolution, color spaces, normal convention and bake seam inspection |
| Animation | Intended frame range, pivots, representative poses and deformation checks |
| Export | Reimport into a separate scene or engine and compare scale, orientation, materials and motion |

The audit helper reports measurable indicators. It cannot judge artistic fidelity, intentional open boundaries, UV overlap or engine compatibility. Inspect those separately. Do not treat an audit with no warnings as proof of a production-ready asset.
