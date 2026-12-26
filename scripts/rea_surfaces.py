"""Optional procedural surface variation for Blender Principled materials.

Call decorate(material, settings) after setting the base color and roughness.
Noise uses object coordinates. Set scale and bump_distance for your scene units.
"""

PRESETS = {
    "paint": {"scale": 35, "variation": 0.05, "roughness_range": (0.3, 0.5), "bump_distance": 0.002},
    "stone": {"scale": 7, "variation": 0.22, "roughness_range": (0.65, 0.9), "bump_distance": 0.025},
    "metal": {"scale": 55, "variation": 0.04, "roughness_range": (0.18, 0.38), "bump_distance": 0.001},
    "fabric": {"scale": 120, "variation": 0.10, "roughness_range": (0.7, 0.95), "bump_distance": 0.004},
}


def decorate(material, settings):
    """Add subtle noise color, roughness and bump. Accept a preset name or dict.

    A dict may include preset, scale, variation, roughness_range,
    bump_distance and bump_strength. Values are starting points for art direction.
    """
    import bpy
    if isinstance(settings, str):
        settings = {"preset": settings}
    preset = settings.get("preset", "paint")
    if preset not in PRESETS:
        raise ValueError("Unknown surface preset: " + preset)
    options = {**PRESETS[preset], **settings}
    scale = float(options["scale"])
    variation = float(options["variation"])
    distance = float(options["bump_distance"])
    strength = float(options.get("bump_strength", 0.2))
    low, high = options["roughness_range"]
    if scale <= 0 or distance < 0 or not 0 <= variation <= 1 or not 0 <= strength <= 1:
        raise ValueError("Invalid surface parameters")
    if not 0 <= low <= high <= 1:
        raise ValueError("Roughness range must be within 0 to 1")
    material.use_nodes = True
    nodes = material.node_tree.nodes
    links = material.node_tree.links
    shader = next(n for n in nodes if n.type == "BSDF_PRINCIPLED")
    base = tuple(shader.inputs["Base Color"].default_value)
    coords = nodes.new("ShaderNodeTexCoord")
    coords.location = (-850, 0)
    noise = nodes.new("ShaderNodeTexNoise")
    noise.location = (-630, 0)
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 3
    links.new(coords.outputs["Object"], noise.inputs["Vector"])
    color = nodes.new("ShaderNodeValToRGB")
    color.location = (-380, 260)
    color.color_ramp.elements[0].color = tuple(c*(1-variation) for c in base[:3]) + (1,)
    color.color_ramp.elements[1].color = base
    links.new(noise.outputs["Fac"], color.inputs["Fac"])
    links.new(color.outputs["Color"], shader.inputs["Base Color"])
    rough = nodes.new("ShaderNodeMapRange")
    rough.location = (-370, -10)
    rough.inputs["To Min"].default_value = low
    rough.inputs["To Max"].default_value = high
    links.new(noise.outputs["Fac"], rough.inputs["Value"])
    links.new(rough.outputs["Result"], shader.inputs["Roughness"])
    if distance:
        bump = nodes.new("ShaderNodeBump")
        bump.location = (-130, -230)
        bump.inputs["Strength"].default_value = strength
        bump.inputs["Distance"].default_value = distance
        links.new(noise.outputs["Fac"], bump.inputs["Height"])
        links.new(bump.outputs["Normal"], shader.inputs["Normal"])
    return material
