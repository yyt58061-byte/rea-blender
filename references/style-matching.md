# Style matching

Build a style sheet from the supplied reference before choosing a look. Record at least the dominant shapes, proportion ratios, edge treatment, color and value groups, surface response, detail density, lighting direction and camera assumptions. Use measured pixels or normalized coordinates for key landmarks. Keep observation and inference separate.

## Choose the right rendering language

| Reference cues | Modeling and shading response |
| --- | --- |
| Photoreal or cinematic | Plausible scale, layered PBR surfaces, restrained wear, calibrated lighting and detailed silhouettes |
| Painterly or hand-painted | Designed value shapes, visible brush-scale variation, painted accents and simplified geometry where appropriate |
| Cel shaded | Controlled shadow bands, deliberate outlines and flat color regions; test the chosen renderer's shader support |
| Low-poly | Intentional facets, clean planes, limited bevels and a consistent polygon language |
| Pixel or retro | Match pixel grid and texture filtering, use a low-resolution render and nearest-neighbor upscale when requested |
| Clay or toy | Broad rounded transitions, soft highlights and clean material separation |

These are starting hypotheses. Match the specific reference instead of imposing a category.

## Compare in passes

1. Render at the reference aspect ratio and camera. Compare silhouettes and landmark positions. Use an overlay or side-by-side image if available.
2. Compare large light and dark regions. Adjust light and exposure before modifying base colors to compensate.
3. Compare highlights, roughness, edge width, texture frequency and color accents. Inspect a crop at the intended output resolution.
4. Revise the largest visible discrepancy and render again. Record what changed and whether it improved the comparison.
5. Inspect another angle. Mark unseen surfaces as inferred. A single view cannot establish exact hidden geometry.

For equally sized, aligned images, Blender can produce a three-panel comparison.

```sh
blender --background --python scripts/compare_views.py -- --reference reference.png --render render.png --output comparison.png
```

The panels show reference, render and a half-opacity overlay. The reported RGB error is sensitive to alignment, lighting and color management. Use it as a diagnostic alongside visual review.

For multiple views, use consistent landmarks and dimensions across all views. If views conflict, document the conflict and choose the view most important to the deliverable.
