#!/usr/bin/env python3
"""Render turntable previews via Blender if available. Does not modify source meshes."""
from __future__ import annotations

import json
import shutil
import subprocess
import tempfile
from pathlib import Path

POC = Path(__file__).resolve().parents[1]
PREV = POC / "previews"
OUTS = {
    "hunyuan-mini": POC / "output" / "hunyuan-mini" / "mongle_shape.glb",
    "hunyuan-mv": POC / "output" / "hunyuan-mv" / "mongle_multiview.glb",
    "triposr": POC / "output" / "triposr" / "mongle.glb",
}

BLENDER_SCRIPT = r'''
import bpy, sys, math
from mathutils import Vector
argv = sys.argv[sys.argv.index("--")+1:]
glb_path, out_mp4 = argv[0], argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
# import
ext = glb_path.lower()
if ext.endswith('.glb') or ext.endswith('.gltf'):
    bpy.ops.import_scene.gltf(filepath=glb_path)
elif ext.endswith('.obj'):
    bpy.ops.wm.obj_import(filepath=glb_path)
# collect meshes
meshes = [o for o in bpy.context.scene.objects if o.type=='MESH']
if not meshes:
    raise SystemExit('no mesh')
# join
bpy.ops.object.select_all(action='DESELECT')
for o in meshes:
    o.select_set(True)
bpy.context.view_layer.objects.active = meshes[0]
if len(meshes)>1:
    bpy.ops.object.join()
obj = bpy.context.view_layer.objects.active
# normalize size
bpy.ops.object.origin_set(type='ORIGIN_GEOMETRY', center='BOUNDS')
obj.location = (0,0,0)
dims = obj.dimensions
scale = 2.0 / max(dims.x, dims.y, dims.z, 1e-6)
obj.scale = (scale, scale, scale)
bpy.ops.object.transform_apply(scale=True)
# camera
cam_data = bpy.data.cameras.new('Cam')
cam = bpy.data.objects.new('Cam', cam_data)
bpy.context.scene.collection.objects.link(cam)
bpy.context.scene.camera = cam
cam.location = (0, -4.5, 1.2)
cam.rotation_euler = (math.radians(75), 0, 0)
# light
light_data = bpy.data.lights.new('Key', 'AREA')
light_data.energy = 400
light = bpy.data.objects.new('Key', light_data)
bpy.context.scene.collection.objects.link(light)
light.location = (3, -2, 4)
# world
world = bpy.data.worlds.new('World')
bpy.context.scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs[0].default_value = (0.85, 0.85, 0.88, 1)
bg.inputs[1].default_value = 1.0
# animation turntable 10s 24fps
scene = bpy.context.scene
scene.frame_start = 1
scene.frame_end = 240
obj.rotation_mode = 'XYZ'
obj.keyframe_insert(data_path='rotation_euler', frame=1)
obj.rotation_euler[2] = math.radians(360)
obj.keyframe_insert(data_path='rotation_euler', frame=240)
for fc in obj.animation_data.action.fcurves:
    for kp in fc.keyframe_points:
        kp.interpolation = 'LINEAR'
scene.render.engine = 'BLENDER_EEVEE_NEXT' if hasattr(bpy.types, 'EEVEE') else 'BLENDER_EEVEE'
scene.render.resolution_x = 720
scene.render.resolution_y = 720
scene.render.fps = 24
scene.render.filepath = out_mp4
scene.render.image_settings.file_format = 'FFMPEG'
scene.render.ffmpeg.format = 'MPEG4'
scene.render.ffmpeg.codec = 'H264'
bpy.ops.render.render(animation=True)
print('WROTE', out_mp4)
'''


def find_blender() -> str | None:
    w = shutil.which("blender")
    if w:
        return w
    base = Path(r"C:\Program Files\Blender Foundation")
    if base.exists():
        cands = sorted(base.glob("Blender */blender.exe"))
        if cands:
            return str(cands[-1])
    return None


def main() -> int:
    PREV.mkdir(parents=True, exist_ok=True)
    blender = find_blender()
    report = {"blender": blender, "renders": {}}
    if not blender:
        report["skipped"] = "Blender not installed"
        (PREV / "blender_skip.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
        print(json.dumps(report, indent=2))
        return 0
    script = Path(tempfile.gettempdir()) / "mongle_turntable.py"
    script.write_text(BLENDER_SCRIPT, encoding="utf-8")
    for name, glb in OUTS.items():
        out = PREV / f"{name}-turntable.mp4"
        if not glb.exists():
            report["renders"][name] = {"skipped": f"missing {glb}"}
            continue
        # copy mesh to temp so Blender never overwrites source path content via export
        tmp_mesh = Path(tempfile.gettempdir()) / f"mongle_tt_{name}{glb.suffix}"
        shutil.copy2(glb, tmp_mesh)
        cmd = [blender, "-b", "-P", str(script), "--", str(tmp_mesh), str(out)]
        p = subprocess.run(cmd, capture_output=True, text=True)
        report["renders"][name] = {
            "exit": p.returncode,
            "out": str(out),
            "exists": out.exists(),
            "stderr_tail": (p.stderr or "")[-500:],
        }
        print(name, p.returncode, out.exists())
    (PREV / "blender_report.json").write_text(json.dumps(report, indent=2), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
