"""Benchmark one 1080x1920 frame on the CI runner.

Run: blender -b -P scripts/bench_scene.py -- cycles|eevee
Prints a line:  BENCH engine=<id> sec_per_frame=<float> res=1080x1920
"""
import sys
import time

import bpy

mode = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "cycles"

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.resolution_x, scene.render.resolution_y = 1080, 1920
scene.render.resolution_percentage = 100
scene.render.fps = 60
scene.render.filepath = "/tmp/bench.png"


def set_engine(candidates):
    for ident in candidates:
        try:
            scene.render.engine = ident
            return ident
        except TypeError:
            continue
    raise SystemExit(f"no usable engine in {candidates}")


if mode == "cycles":
    engine = set_engine(["CYCLES"])
    scene.cycles.device = "CPU"
    scene.cycles.samples = 32
    scene.cycles.use_denoising = True
else:
    engine = set_engine(["BLENDER_EEVEE_NEXT", "BLENDER_EEVEE"])


def mat(color, rough):
    m = bpy.data.materials.new("m")
    m.use_nodes = True
    bsdf = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = color
    bsdf.inputs["Roughness"].default_value = rough
    return m


bpy.ops.mesh.primitive_plane_add(size=30)
bpy.context.object.data.materials.append(mat((0.6, 0.5, 0.35, 1), 0.7))
for i, (x, c) in enumerate([(-1.6, (0.1, 0.4, 0.9, 1)), (0, (0.9, 0.2, 0.1, 1)), (1.6, (0.1, 0.8, 0.3, 1))]):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.7, location=(x, 0, 0.7), segments=64, ring_count=32)
    bpy.ops.object.shade_smooth()
    bpy.context.object.data.materials.append(mat(c, 0.25))
bpy.ops.object.light_add(type="SUN", location=(4, -4, 8))
bpy.context.object.data.energy = 4.0
bpy.ops.object.camera_add(location=(0, -7, 2.2), rotation=(1.35, 0, 0))
scene.camera = bpy.context.object
world = bpy.data.worlds.new("w")
world.use_nodes = True
next(n for n in world.node_tree.nodes if n.type == "BACKGROUND").inputs["Color"].default_value = (0.25, 0.45, 0.9, 1)
scene.world = world

t0 = time.time()
bpy.ops.render.render(write_still=True)
dt = time.time() - t0
print(f"BENCH engine={engine} sec_per_frame={dt:.2f} res=1080x1920")
