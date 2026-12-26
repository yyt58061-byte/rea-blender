---
name: rea-blender
description: Guide high-fidelity Blender recreation of authorized image and game-art references. Use for art direction, style matching, production modeling, materials, rendering, game asset validation, and coordinated agent workflows. Not for weapon construction or cybersecurity workflows.
---

# REA Blender

Turn a visual reference into an editable, inspectable 3D interpretation. Aim for the requested appearance, scale and intended use. A single image cannot determine hidden geometry or exact materials. State important assumptions and distinguish observed details from inferred ones.

For high-fidelity work, read [references/production-pipeline.md](references/production-pipeline.md) and [references/style-matching.md](references/style-matching.md). For multi-agent work, read [references/agents.md](references/agents.md). If delegation is unavailable, perform the same roles sequentially in the current agent. Never assume a shared Blender session.

For AI slop removal or requests to remove an AI-generated look, use [references/art-review.md](references/art-review.md). Review the actual rendered scene, record visible defects, revise the highest-impact ones and render again. Preserve intentional stylization. This is a review process, not a guarantee of a particular aesthetic.

For a playable map or large environment, read [references/world-building.md](references/world-building.md). Plan routes, landmarks, distinct building types, environmental transitions and views before scattering details.

## Choose the workflow

- For a single prop or simple scene, use the scene builder in [scripts/build_scene.py](scripts/build_scene.py) with a JSON specification. Read [references/scene-spec.md](references/scene-spec.md) first.
- For complex silhouettes, sculpted forms, characters, rigs, simulations or detailed animation, use native Blender tools and targeted Python. Read [references/modeling.md](references/modeling.md) for decisions and checks. The builder is a starting point, not a universal generator.
- For visual matching, read [references/matching.md](references/matching.md). Use the user's supplied images or authorized local assets. Do not invent unseen details as facts.
- For material-heavy references, read [references/texture-workflow.md](references/texture-workflow.md). For complex requests, use the brief in [references/brief.md](references/brief.md).
- When matching a camera from manually identified landmarks, use [scripts/fit_camera.py](scripts/fit_camera.py). Inspect the residual and verify the pose visually.
- For a game-ready asset, also read [references/game-assets.md](references/game-assets.md).
- Before final delivery, use [references/quality-gates.md](references/quality-gates.md). The read-only [scripts/audit_scene.py](scripts/audit_scene.py) reports evaluated geometry and scene metrics.
- For procedural surface variation, use [scripts/rea_surfaces.py](scripts/rea_surfaces.py) as an optional Blender Python module. Read its parameter documentation and inspect the result under neutral lighting.

## Work in stages

1. Inspect the reference and user constraints. Identify the subject, intended camera, dimensions or a scale assumption, art style, deliverable and available views. If a missing detail is not essential, choose a reversible assumption and record it.
2. Inspect the current Blender scene before editing. Preserve unrelated objects and unsaved work. Create a named collection or separate scene. Use a new output path and obtain permission before replacing existing files.
3. Block the largest masses and camera first. Compare silhouette, negative space, proportions and depth ordering against the reference. Correct these before adding detail.
4. Build forms with the appropriate method. Prefer editable modifiers and shared materials where useful. Add the details that explain scale and construction. Match the reference's shape language, edge treatment, roughness and palette.
5. Render a preview from the reference viewpoint. Inspect the actual image when a visual tool is available. Record the largest differences, change the highest-impact ones and render again. Check a second angle when the task requires a reusable 3D asset. Repeat until the requested fidelity is met or the remaining limits are clear.
6. Validate dimensions, transforms, geometry, materials and deliverables. Save the editable scene and any requested renders or exports. Report paths, tested views, assumptions and limitations. Mark checks that could not be performed as untested.

## Operational notes

Use Blender's available Python API version and inspect errors rather than assuming operators exist. Run the bundled builder only in background Blender. It creates a fresh scene in that process and refuses to overwrite its output. For a live session, use a separate scene or collection and do not run the background entrypoint.

Use only authorized references and assets. Do not include unrelated private files in deliverables. For weapons or weapon components, do not provide identification, construction, usage or troubleshooting assistance. Offer a non-weapon visual asset instead.
