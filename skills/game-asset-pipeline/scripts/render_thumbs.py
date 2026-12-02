"""Render one thumbnail per .glb, same camera and light for every model, so sources can be compared side by side.

Run inside Blender:
    blender -b --factory-startup --python <skill>/scripts/render_thumbs.py -- <out_dir> <size_px> <model> [<model> ...]
Models are .glb or .obj (with .mtl textures).
Each model is centred and scaled to fit; a 3/4 orthographic view; Workbench renderer with texture/material colour.
"""
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector


def setup_scene(size: int):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = size
    scene.render.resolution_y = size
    scene.render.film_transparent = False
    shading = scene.display.shading
    shading.light = "STUDIO"
    shading.color_type = "TEXTURE"
    shading.show_shadows = False
    shading.show_cavity = False
    scene.world = bpy.data.worlds.new("w")
    scene.world.color = (0.92, 0.92, 0.9)
    cam_data = bpy.data.cameras.new("cam")
    cam_data.type = "ORTHO"
    cam = bpy.data.objects.new("cam", cam_data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    return scene, cam


def frame(scene, cam):
    meshes = [o for o in scene.objects if o.type == "MESH"]
    lo = Vector((1e9, 1e9, 1e9))
    hi = Vector((-1e9, -1e9, -1e9))
    for o in meshes:
        for c in o.bound_box:
            w = o.matrix_world @ Vector(c)
            lo = Vector(map(min, lo, w))
            hi = Vector(map(max, hi, w))
    centre = (lo + hi) / 2
    extent = max((hi - lo).length, 1e-6)
    direction = Vector((1.0, -1.2, 0.8)).normalized()
    cam.location = centre + direction * extent * 3
    cam.rotation_euler = (-direction).to_track_quat("-Z", "Y").to_euler()
    cam.data.ortho_scale = extent * 1.05
    cam.data.clip_end = extent * 10
    cam.data.clip_start = extent * 0.01  # the 0.1 m default clips away anything smaller (a 1.4 cm blueberry)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    out_dir, size, files = Path(argv[0]).resolve(), int(argv[1]), [Path(a).resolve() for a in argv[2:]]
    out_dir.mkdir(parents=True, exist_ok=True)
    for f in files:
        out = out_dir / (f.stem + ".png")
        if out.exists():
            continue
        scene, cam = setup_scene(size)
        try:
            if f.suffix.lower() == ".obj":
                bpy.ops.wm.obj_import(filepath=str(f))
            else:
                bpy.ops.import_scene.gltf(filepath=str(f))
        except Exception as e:
            print(f"[thumbs] failed {f.name}: {e}")
            continue
        frame(scene, cam)
        scene.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
    print(f"[thumbs] done {len(files)}")


main()
