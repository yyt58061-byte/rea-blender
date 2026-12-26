# REA Blender

An agent skill for interpreting visual references as editable Blender scenes. It combines a production workflow, optional agent delegation, a JSON scene builder, camera fitting, procedural surfaces and evaluated mesh audits.

## Install

Download the repository using Code → Download ZIP and extract it. Copy the repository folder into your agent's skills directory as `rea-blender`. For Codex, use `$CODEX_HOME/skills/rea-blender` or `~/.codex/skills/rea-blender` when `CODEX_HOME` is unset. Restart or refresh the agent if it does not discover the skill.

Other agents can read [SKILL.md](SKILL.md) and its linked references directly. They need access to Blender and a way to execute scripts or operate its UI. The camera fitter uses standard Python. The scene builder requires Blender's Python environment.

When the host supports authorized delegation, the skill assigns reference analysis, geometry and surface review to up to three workers. The coordinator owns the live Blender session. Without delegation, the same passes run sequentially.

## Try an example

From the skill folder, with Blender on your PATH:

```sh
blender --background --factory-startup --python scripts/build_scene.py -- --spec examples/lantern.json --output lantern.blend --render lantern.png
```

Choose new output filenames in an existing directory. The builder refuses to overwrite files. Open the .blend to inspect and edit the scene. The [lantern preview](examples/lantern.png) and [cabin preview](examples/cabin.png) show the example specs rendered in Blender.

## Camera fitting

Mark corresponding 3D points and image pixels in a JSON file. Pixel coordinates start at the top left. See [the example](examples/landmarks/box.json).

```sh
python scripts/fit_camera.py examples/landmarks/box.json
```

Copy the returned `camera` object into a scene spec. The helper assumes a centered camera and a Z-up world. Its solution can depend on the initial pose. Check the result against a render.

## Validation

```sh
python -m unittest discover -s tests
blender --background your-scene.blend --python scripts/audit_scene.py
```

The audit reports evaluated triangle counts, dimensions, UV layers, material slots and topology indicators. Visual fidelity and engine compatibility require separate checks.

```sh
blender --background --python scripts/compare_views.py -- --reference reference.png --render render.png --output comparison.png
```

The optional surface presets in [rea_surfaces.py](scripts/rea_surfaces.py) can be used through the `surface` field. The [reference guides](references) cover production review.

## Larger map example

The [Greywater Crossing scene](examples/greywater/Greywater-Crossing.blend) includes a packed camera-background reference and a text block named `REA Reference Notes`. Enter camera view to inspect the overlay. Review the [map view](examples/greywater/map.png), [detail view](examples/greywater/detail.png) and [review log](examples/greywater/review.md).

```sh
blender --background --factory-startup --python examples/greywater/greywater_map.py -- --output greywater.blend --render greywater.png
```

This is a stylized environment study with procedural materials and combined meshes. It has not been validated as a playable level or for a specific game engine.

## Limits

The skill guides an agent through modeling. It cannot guarantee exact reproduction of arbitrary images or recover hidden surfaces. Complex organic forms, textures and rigs require additional work. Use references and assets you have permission to use.

## License

MIT. See [LICENSE](LICENSE).
