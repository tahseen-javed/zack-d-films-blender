"""DEMO-0001: pipeline smoke test. Tiny cobalt room that exercises the style features:
Poly Haven floor + HDRI, amber practical + cool fill, red neon ring, green neon bar,
glowing 3D "?", two POV-style wide cameras with drift, DOF and a hard cut at 1.0 s.
"""
import math

import bpy

import polyhaven as ph


def _mat(name, color, rough=0.5, emission=None, strength=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    if emission:
        b.inputs["Emission Color"].default_value = (*emission, 1)
        b.inputs["Emission Strength"].default_value = strength
    return m


def _camera(scene, name, loc0, loc1, f1, f2, target):
    cam = bpy.data.cameras.new(name)
    cam.lens = 24
    cam.sensor_fit = "HORIZONTAL"  # wide lens across the portrait width
    cam.dof.use_dof = True
    cam.dof.focus_object = target
    cam.dof.aperture_fstop = 1.8
    obj = bpy.data.objects.new(name, cam)
    scene.collection.objects.link(obj)
    con = obj.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    obj.location = loc0
    obj.keyframe_insert(data_path="location", frame=f1)
    obj.location = loc1
    obj.keyframe_insert(data_path="location", frame=f2)
    return obj


def build(profile, fps):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    try:
        scene.view_settings.view_transform = "AgX"
    except TypeError:
        pass

    # --- room (cobalt walls, Poly Haven floor) ---
    floor_id = ph.find("textures", "floor", "wood")
    bpy.ops.mesh.primitive_plane_add(size=12)
    bpy.context.object.data.materials.append(ph.texture_material(floor_id, "1k", scale=3.0))
    cobalt = _mat("cobalt", (0.02, 0.10, 0.60), 0.6)
    bpy.ops.mesh.primitive_plane_add(size=12, location=(0, 4, 3), rotation=(math.pi / 2, 0, 0))
    bpy.context.object.data.materials.append(cobalt)
    bpy.ops.mesh.primitive_plane_add(size=12, location=(-4, 0, 3), rotation=(math.pi / 2, 0, math.pi / 2))
    bpy.context.object.data.materials.append(cobalt)
    ph.hdri_world(scene, ph.find("hdris", "indoor"), "1k", strength=0.15)

    # --- subject + annotations ---
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5, location=(0, 2, 0.5), segments=64, ring_count=32)
    bpy.ops.object.shade_smooth()
    subject = bpy.context.object
    subject.data.materials.append(_mat("subject", (0.9, 0.9, 0.95), 0.2))

    bpy.ops.mesh.primitive_torus_add(major_radius=0.75, minor_radius=0.03, location=(0, 2, 0.5), rotation=(1.2, 0, 0.3))
    ring = bpy.context.object
    ring.data.materials.append(_mat("neon_red", (1, 0.05, 0.05), 0.3, (1, 0.05, 0.05), 14.0))
    ring.keyframe_insert(data_path="rotation_euler", frame=1)
    ring.rotation_euler[2] += math.pi
    ring.keyframe_insert(data_path="rotation_euler", frame=int(2 * fps))

    bpy.ops.mesh.primitive_cube_add(size=1, location=(-1.2, 1.6, 0.02))
    bar = bpy.context.object
    bar.scale = (0.03, 1.5, 0.02)
    bar.data.materials.append(_mat("neon_green", (0.1, 1, 0.2), 0.3, (0.1, 1, 0.2), 10.0))

    bpy.ops.object.text_add(location=(0, 2, 1.7), rotation=(math.pi / 2, 0, 0))
    q = bpy.context.object
    q.data.body = "?"
    q.data.size = 0.7
    q.data.extrude = 0.03
    q.data.align_x = "CENTER"
    q.data.materials.append(_mat("neon_q", (1, 0.85, 0.3), 0.3, (1, 0.85, 0.3), 7.0))

    # --- lights: amber practical + cool fill ---
    bpy.ops.object.light_add(type="POINT", location=(0.6, 1.4, 2.8))
    bpy.context.object.data.energy = 700
    bpy.context.object.data.color = (1.0, 0.65, 0.3)
    bpy.ops.object.light_add(type="AREA", location=(-2, -2, 2.5))
    bpy.context.object.data.energy = 250
    bpy.context.object.data.size = 3
    bpy.context.object.data.color = (0.5, 0.7, 1.0)

    # --- two POV-style cameras with drift and a hard cut at 1.0 s ---
    cut = int(fps) + 1
    cam_a = _camera(scene, "camA", (0, -3.0, 1.5), (0, -2.4, 1.5), 1, cut - 1, subject)
    cam_b = _camera(scene, "camB", (1.2, 0.2, 0.4), (0.8, 0.5, 0.45), cut, int(2 * fps), subject)
    scene.timeline_markers.new("A", frame=1).camera = cam_a
    scene.timeline_markers.new("B", frame=cut).camera = cam_b
    scene.camera = cam_a
