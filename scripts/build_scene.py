"""Build an editable scene from a JSON spec in background Blender."""
import argparse
import json
import math
from pathlib import Path
import sys

import bpy
from mathutils import Matrix, Vector


def rgb(value):
    """Convert an sRGB hex color to scene-linear RGBA."""
    h = value.removeprefix("#")
    if len(h) != 6:
        raise ValueError("Expected a six-digit hex color")
    def linear(c):
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return tuple(linear(int(h[i:i + 2], 16) / 255) for i in (0, 2, 4)) + (1.0,)


def vector(value):
    if len(value) != 3:
        raise ValueError("Expected three coordinates")
    return Vector(value)


def aim(obj, target):
    obj.rotation_euler = (vector(target) - obj.location).to_track_quat("-Z", "Y").to_euler()


def material(name, spec):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = rgb(spec["color"])
    mat.use_nodes = True
    shader = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    shader.inputs["Base Color"].default_value = mat.diffuse_color
    shader.inputs["Roughness"].default_value = spec.get("roughness", 0.45)
    shader.inputs["Metallic"].default_value = spec.get("metallic", 0.0)
    shader.inputs["Emission Color"].default_value = mat.diffuse_color
    shader.inputs["Emission Strength"].default_value = spec.get("emission", 0.0)
    if "surface" in spec:
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from rea_surfaces import decorate
        decorate(mat, spec["surface"])
    return mat


def create_object(spec, mats, objects):
    kind = spec["type"]
    if kind == "cube":
        bpy.ops.mesh.primitive_cube_add()
    elif kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=48, ring_count=24)
    elif kind == "cylinder":
        bpy.ops.mesh.primitive_cylinder_add(vertices=64)
    elif kind == "cone":
        bpy.ops.mesh.primitive_cone_add(vertices=64)
    elif kind == "torus":
        bpy.ops.mesh.primitive_torus_add(major_segments=64, minor_segments=16)
    elif kind == "plane":
        bpy.ops.mesh.primitive_plane_add()
    elif kind == "mesh":
        mesh = bpy.data.meshes.new(spec["name"] + " mesh")
        mesh.from_pydata(spec["vertices"], [], spec["faces"])
        mesh.update()
        obj = bpy.data.objects.new(spec["name"], mesh)
        bpy.context.collection.objects.link(obj)
    elif kind == "curve":
        curve = bpy.data.curves.new(spec["name"] + " curve", "CURVE")
        curve.dimensions = "3D"
        curve.bevel_depth = spec.get("radius", 0.04)
        curve.bevel_resolution = 4
        spline = curve.splines.new("POLY")
        spline.points.add(len(spec["points"]) - 1)
        for point, co in zip(spline.points, spec["points"]):
            point.co = (*co, 1)
        spline.use_cyclic_u = spec.get("closed", False)
        obj = bpy.data.objects.new(spec["name"], curve)
        bpy.context.collection.objects.link(obj)
    else:
        raise ValueError("Unknown object type: " + kind)
    if kind not in ("mesh", "curve"):
        obj = bpy.context.object
    obj.name = spec["name"]
    if "parent" in spec:
        obj.parent = objects[spec["parent"]]
    obj.location = vector(spec.get("location", [0, 0, 0]))
    obj.rotation_euler = tuple(math.radians(v) for v in spec.get("rotation", [0, 0, 0]))
    obj.scale = vector(spec.get("scale", [1, 1, 1]))
    if "material" in spec:
        obj.data.materials.append(mats[spec["material"]])
    if spec.get("smooth") and kind != "curve":
        for face in obj.data.polygons:
            face.use_smooth = True
    if spec.get("bevel", 0) and kind != "curve":
        # Bake object scale into mesh coordinates so bevel width is uniform.
        scale = tuple(obj.scale)
        if any(abs(v) < 1e-9 for v in scale):
            raise ValueError("Cannot bevel an object with zero scale")
        obj.data.transform(Matrix.Diagonal((*scale, 1.0)))
        if scale[0] * scale[1] * scale[2] < 0:
            obj.data.flip_normals()
        obj.scale = (1, 1, 1)
        bevel = obj.modifiers.new("Edge highlights", "BEVEL")
        bevel.width = spec["bevel"]
        bevel.segments = 3
        bevel.limit_method = "ANGLE"
        normals = obj.modifiers.new("Corner normals", "WEIGHTED_NORMAL")
        normals.keep_sharp = True
    for key in spec.get("keys", []):
        frame = key["frame"]
        if "location" in key:
            obj.location = vector(key["location"])
            obj.keyframe_insert(data_path="location", frame=frame)
        if "rotation" in key:
            obj.rotation_euler = tuple(math.radians(v) for v in key["rotation"])
            obj.keyframe_insert(data_path="rotation_euler", frame=frame)
    return obj


def bounds(objects):
    bpy.context.view_layer.update()
    points = [obj.matrix_world @ Vector(corner) for obj in objects
              for corner in obj.bound_box]
    low = Vector(tuple(min(p[i] for p in points) for i in range(3)))
    high = Vector(tuple(max(p[i] for p in points) for i in range(3)))
    return (low + high) / 2, max((high - low).length / 2, 0.1), points


def add_camera(scene, spec, center, radius, points):
    data = bpy.data.cameras.new("Reference camera")
    data.sensor_fit = "HORIZONTAL"
    data.sensor_width = 36
    obj = bpy.data.objects.new("Reference camera", data)
    bpy.context.collection.objects.link(obj)
    target = spec.get("target", list(center))
    obj.location = vector(spec.get("location", list(center + Vector((1, -1.5, 1.1)) * radius)))
    aim(obj, target)
    if spec.get("ortho", True):
        data.type = "ORTHO"
        inv = obj.rotation_euler.to_matrix().inverted()
        projected = [inv @ (p - vector(target)) for p in points]
        aspect = scene.render.resolution_x / scene.render.resolution_y
        width = max(abs(p.x) for p in projected) * 2
        height = max(abs(p.y) for p in projected) * 2
        data.ortho_scale = spec.get("scale", max(width, height * aspect) * 1.18)
    else:
        data.lens = spec.get("lens", 45)
    data.clip_end = max(1000, radius * 100)
    scene.camera = obj


def add_light(spec):
    data = bpy.data.lights.new("Area light", "AREA")
    data.energy = spec["power"]
    data.shape = "DISK"
    data.size = spec["size"]
    data.color = rgb(spec.get("color", "#ffffff"))[:3]
    obj = bpy.data.objects.new("Area light", data)
    bpy.context.collection.objects.link(obj)
    obj.location = vector(spec["location"])
    aim(obj, spec["target"])


def main():
    if not bpy.app.background:
        raise RuntimeError("Run this script in background Blender only")
    parser = argparse.ArgumentParser()
    parser.add_argument("--spec", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--render")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    output = Path(args.output).resolve()
    render = Path(args.render).resolve() if args.render else None
    for path in (output, render):
        if path and (path.exists() or not path.parent.is_dir()):
            raise ValueError("Output must be a new file in an existing directory: " + str(path))
    if output.suffix.lower() != ".blend" or (render and render.suffix.lower() != ".png"):
        raise ValueError("Expected .blend output and optional .png render")
    spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
    if not spec.get("objects"):
        raise ValueError("At least one object is required")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.resolution_x, scene.render.resolution_y = spec.get("resolution", [960, 720])
    scene.render.resolution_percentage = 100
    scene.frame_start, scene.frame_end = spec.get("frames", [1, 250])
    scene.world = bpy.data.worlds.new("World")
    scene.world.use_nodes = True
    bg = next(n for n in scene.world.node_tree.nodes if n.type == "BACKGROUND")
    bg.inputs["Color"].default_value = rgb(spec.get("world", "#404957"))
    bg.inputs["Strength"].default_value = 0.5
    mats = {name: material(name, data) for name, data in spec.get("materials", {}).items()}
    objects = {}
    for item in spec["objects"]:
        if item["name"] in objects:
            raise ValueError("Duplicate object name: " + item["name"])
        objects[item["name"]] = create_object(item, mats, objects)
    center, radius, points = bounds(objects.values())
    add_camera(scene, spec.get("camera", {}), center, radius, points)
    lights = spec.get("lights")
    if lights is None:
        lights = [{"location": list(center + Vector(offset) * radius),
                   "target": list(center), "power": power * radius ** 2,
                   "size": size * radius, "color": color}
                  for offset, power, size, color in [
                      ((1, -1.5, 2), 500, 1.5, "#fff0db"),
                      ((-1.5, -0.5, 1), 250, 1.2, "#dceaff"),
                      ((0, 1.5, 1.5), 400, 1.0, "#ffffff")]]
    for light in lights:
        add_light(light)
    scene.frame_set(scene.frame_start)
    scene.render.image_settings.file_format = "PNG"
    bpy.ops.wm.save_as_mainfile(filepath=str(output))
    if render:
        scene.render.filepath = str(render)
        bpy.ops.render.render(write_still=True)
    print("Saved", output, "objects", len(objects))


if __name__ == "__main__":
    main()
