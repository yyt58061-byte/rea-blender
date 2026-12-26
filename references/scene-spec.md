# Scene specification

The builder accepts UTF-8 JSON and runs in background Blender 4.x or later. It creates a fresh scene, so never run its entrypoint in a live unsaved session.

Run from the skill directory, replacing paths with actual locations.

```sh
blender --background --factory-startup --python scripts/build_scene.py -- --spec examples/lantern.json --output /path/to/lantern.blend --render /path/to/lantern.png
```

Output parent directories must exist. Existing output files are refused. Omit the render flag for a .blend only. Rendering uses the installed Blender renderer and may take time.

## Fields

- `materials` maps names to objects with `color` (sRGB hex), optional `roughness`, `metallic`, and `emission` (strength). Optional `surface` accepts a preset name (paint, stone, metal, fabric) or a settings object described in `scripts/rea_surfaces.py`. Tune scale and bump distance to the asset's units.
- `objects` is a list. Each entry needs a unique `name` and `type`. Supported types are `cube`, `sphere`, `cylinder`, `cone`, `torus`, `plane`, `mesh`, and `curve`.
- `location` and `rotation` are three numbers. Rotation is Euler degrees. `scale` is a three-component object scale. Primitive dimensions use Blender defaults before scale.
- `material` names a declared material. `bevel` bakes mesh scale and adds a bevel modifier in scene units. `smooth` enables smooth shading.
- `mesh` needs `vertices` and `faces` in local coordinates. `curve` needs `points` and may set `radius` and `closed`.
- `parent` refers to an earlier object's name. Its transform becomes the parent space. Optional `keys` contains frame and location or rotation entries.
- `camera` accepts `location`, `target`, `ortho` and `scale`. An omitted camera is fitted to the object bounds.
- `lights` optionally lists area lights with `location`, `target`, `power`, `size` and `color`. Omitted lights use a three-light setup.
- `resolution` is a pair of pixel dimensions. `frames` is an optional start/end pair. `world` is a background color in sRGB hex.

The script supports simple forms and rigid animation. For sculpting, geometry nodes, UV painting or rigging, extend the generated scene in Blender.
