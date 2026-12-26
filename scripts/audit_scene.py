"""Read-only metrics for evaluated Blender meshes.

Run in background Blender with an existing .blend file. Reports to stdout.
The audit does not save or modify the source file.
"""
import json


def audit_objects(objects, depsgraph, topology=True):
    import bpy
    import bmesh
    from mathutils import Vector

    result = []
    for obj in objects:
        if obj.type != "MESH":
            continue
        evaluated = obj.evaluated_get(depsgraph)
        mesh = evaluated.to_mesh(preserve_all_data_layers=True, depsgraph=depsgraph)
        try:
            mesh.calc_loop_triangles()
            corners = [evaluated.matrix_world @ Vector(p) for p in evaluated.bound_box]
            dimensions = [max(p[i] for p in corners) - min(p[i] for p in corners) for i in range(3)]
            row = {
                "name": obj.name,
                "vertices": len(mesh.vertices),
                "triangles": len(mesh.loop_triangles),
                "dimensions": [round(v, 6) for v in dimensions],
                "uv_layers": [uv.name for uv in mesh.uv_layers],
                "materials": [slot.material.name if slot.material else None for slot in obj.material_slots],
                "negative_world_scale": evaluated.matrix_world.to_3x3().determinant() < 0,
                "local_scale": [round(v, 6) for v in obj.scale],
            }
            if topology:
                bm = bmesh.new()
                try:
                    bm.from_mesh(mesh)
                    row["boundary_edges"] = sum(e.is_boundary for e in bm.edges)
                    row["nonmanifold_nonboundary_edges"] = sum(not e.is_manifold and not e.is_boundary for e in bm.edges)
                    row["degenerate_faces"] = sum(f.calc_area() < 1e-10 for f in bm.faces)
                    row["loose_vertices"] = sum(not v.link_edges for v in bm.verts)
                    row["inconsistent_manifold_edges"] = sum(e.is_manifold and not e.is_contiguous for e in bm.edges)
                finally:
                    bm.free()
            result.append(row)
        finally:
            evaluated.to_mesh_clear()
    return {"mesh_count": len(result), "total_triangles": sum(r["triangles"] for r in result),
            "objects": result, "limitations": ["UV overlap, visual fidelity and engine import require separate checks."]}


def main():
    import bpy
    if not bpy.app.background:
        raise RuntimeError("Use audit_objects from a live session, or run this script in background Blender.")
    depsgraph = bpy.context.evaluated_depsgraph_get()
    print(json.dumps(audit_objects(bpy.context.scene.objects, depsgraph), indent=2))


if __name__ == "__main__":
    main()
