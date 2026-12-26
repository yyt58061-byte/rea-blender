# Delegation and fallback

Check whether the host actually exposes a delegation tool and whether the user has authorized delegation. If both are available, use up to three bounded roles for substantial work. If either is unavailable, perform the passes sequentially yourself. Never simulate agent results.

## Roles

1. Reference analyst extracts landmarks, style cues, camera assumptions and a brief. This role does not mutate the live scene.
2. Geometry artist designs the editable forms and proposes scripts or isolated draft files. This role follows the shared scale, axes and naming conventions.
3. Surface and review artist proposes materials, lighting and comparison checks. When only two workers are useful, combine this role with the analyst.

The coordinating agent owns integration and the live Blender session. Give each worker a specific output path or read-only task. Use separate draft files and collections. Do not let workers simultaneously edit the same live scene or output file. Send the same brief with units, coordinate conventions, reference paths and deliverables to each worker.

## Handoff

Request a summary of assumptions, files produced, checks performed and unresolved issues. Review each handoff before integration. Resolve conflicting choices against the reference and target constraints. If a worker fails or stalls, continue the unfinished pass locally. Do not block indefinitely or retry external actions without authorization.

## Single-agent mode

Write the brief, complete the geometry pass, complete the surface pass, then review the rendered result from a fresh checklist. The same quality gates apply. If no Blender execution or visual tool is available, provide scripts and identify the unverified steps.
