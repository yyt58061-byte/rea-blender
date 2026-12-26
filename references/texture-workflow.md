# Texture and material matching

Use this when a reference depends on surface detail.

1. Identify whether visible variation belongs to color, roughness, metallic response, normals, displacement or lighting. Compare highlights across views before painting highlights into base color.
2. Choose UVs for painted or baked assets. Place seams on less visible boundaries and check texel density with a checker. Procedural object coordinates can work for editable render-only scenes.
3. Match broad color regions first. Add wear at plausible contact points and edges with variation in scale. Keep the material readable under neutral lighting.
4. For a game export, bake procedural effects into the maps supported by the target engine. Record color-space assumptions. Inspect the exported asset under the engine's lighting.
5. Compare with the reference at the intended viewing distance. Remove details that create noise or shimmer.

When a reference is a screenshot, its lighting and tone mapping may be unknown. Record that uncertainty and use a neutral comparison render.
