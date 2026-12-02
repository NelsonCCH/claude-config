"""Decimate a dense generated mesh (Hunyuan3D outputs are 0.3-1.5 M triangles) to a working size, for measuring and
fitting, not for shipping.

Run inside Blender:
    blender -b --factory-startup --python <skill>/scripts/decimate.py -- <in.glb> <out.glb> [target_tris]
"""
import sys

import bpy


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    src, dst = argv[0], argv[1]
    target = int(argv[2]) if len(argv) > 2 else 30000
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
    meshes = [o for o in bpy.context.scene.objects if o.type == "MESH"]
    bpy.ops.object.select_all(action="DESELECT")
    for o in meshes:
        o.select_set(True)
    bpy.context.view_layer.objects.active = meshes[0]
    if len(meshes) > 1:
        bpy.ops.object.join()
    obj = bpy.context.view_layer.objects.active
    tris = sum(len(p.vertices) - 2 for p in obj.data.polygons)
    if tris > target:
        mod = obj.modifiers.new("dec", "DECIMATE")
        mod.ratio = target / tris
        bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.export_scene.gltf(filepath=dst, export_format="GLB", use_selection=True)


main()
