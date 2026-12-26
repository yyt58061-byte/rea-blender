# Matching a reference

## Read the image

Separate directly visible evidence from interpretation. Mark the bounding rectangle, major landmarks, occlusion order, symmetry, repeating units and the ground plane. Record relative measurements in image pixels or normalized coordinates. If multiple views exist, identify shared landmarks before estimating depth.

## Camera and scale

For parallel lines that converge, estimate vanishing points and use perspective. For parallel lines that stay parallel, try orthographic. Match camera orientation and focal length using the largest edges. Use one known dimension for scale, or explicitly choose a convenient unit. Avoid deforming the model to compensate for a wrong camera.

## Compare

Render at the reference aspect ratio. Compare silhouettes first, then landmark positions, then value groups and color. An overlay or side-by-side view helps when the host can display images. Change one category at a time. For unknown backs, use plausible construction consistent with visible details and label the inference.

## Style decisions

For low-poly art, control polygon density and planar shading. For clay or toy art, use rounded transitions and broad highlights. For realism, use physically plausible roughness, small bevels and restrained surface variation. For flat illustration, use simple materials, controlled lighting and intentional outlines if needed. Do not add random noise to compensate for missing forms.

## Limits

Single-view reconstruction is underdetermined. Exact visual equivalence, unseen surfaces, texture maps and animation cannot be recovered reliably from one frame. Ask for additional views when they materially affect the result. Treat screenshots of games as visual references and respect asset rights.
