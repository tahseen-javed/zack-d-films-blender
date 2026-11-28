"""CONTENT-20261128-0001 "The Stopped Clock" - POV locked-office deduction short.

ROYAL RED palette (burgundy + gold), corner office + hallway at 9:10 pm, plus a white
blueprint copy of the set on cyan for the floor-plan shots. Everything is built here from
primitives + Poly Haven CC0 materials; people are Tier B vinyl-figure adults (never talk).
Cuts follow the narration word times (scripts/timeline.py). Captions and stopper text are
Blender text objects in scene CAP, composited over the main render in Blender's compositor.
"""
import json
import math
import os
import random

import bmesh
import bpy
from mathutils import Vector

import polyhaven as ph
import timeline as tl

HERE = os.path.dirname(os.path.abspath(__file__))
FONT_URL = "https://github.com/JulietaUla/Montserrat/raw/master/fonts/ttf/Montserrat-ExtraBold.ttf"
BX = 40.0  # blueprint set offset on X
rad = math.radians
R = random.Random(11)
G = {"fps": 60}
_MC = {}


def F(t):
    return int(round(t * G["fps"])) + 1


# ---------------------------------------------------------------- primitives
def link(o, scene=None):
    (scene or bpy.context.scene).collection.objects.link(o)
    return o


def empty(name, loc=(0, 0, 0), parent=None, rot=(0, 0, 0)):
    e = link(bpy.data.objects.new(name, None))
    e.parent, e.location, e.rotation_euler = parent, loc, rot
    return e


def prim(kind, dims, loc=(0, 0, 0), rot=(0, 0, 0), m=None, parent=None, sub=0, bevel=0.0, smooth=True, name=None):
    if kind == "S":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=1)
    elif kind == "C":
        bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=1, depth=2)
    elif kind == "T":
        bpy.ops.mesh.primitive_torus_add(major_radius=dims[0], minor_radius=dims[1], major_segments=64, minor_segments=12)
    elif kind == "K":
        bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=dims[0], radius2=dims[1], depth=dims[2], end_fill_type="NOTHING")
    else:
        bpy.ops.mesh.primitive_cube_add(size=2)
    o = bpy.context.object
    if kind not in "TK":
        o.scale = dims
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if name:
        o.name = name
    o.parent, o.location, o.rotation_euler = parent, loc, rot
    if m:
        o.data.materials.append(m)
    if bevel:
        b = o.modifiers.new("bev", "BEVEL")
        b.width, b.segments = bevel, 3
    if sub:
        s = o.modifiers.new("sub", "SUBSURF")
        s.levels = s.render_levels = sub
    for p in o.data.polygons:
        p.use_smooth = smooth
    return o


def box(x0, x1, y0, y1, z0, z1, m, parent=None, bevel=0.0, name=None):
    return prim("B", ((x1 - x0) / 2, (y1 - y0) / 2, (z1 - z0) / 2), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                m=m, parent=parent, bevel=bevel, smooth=False, name=name)


def size(o):
    vs = [v.co for v in o.data.vertices]
    return max(max(v[i] for v in vs) - min(v[i] for v in vs) for i in range(3)) if vs else 0.0


def star(name, n, r1, r2, depth, m, loc, parent=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    vs = [bm.verts.new((math.sin(i * math.pi / n) * (r1 if i % 2 == 0 else r2),
                        math.cos(i * math.pi / n) * (r1 if i % 2 == 0 else r2), 0)) for i in range(2 * n)]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in ext["geom"]:
        if isinstance(v, bmesh.types.BMVert):
            v.co.z += depth
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    o = link(bpy.data.objects.new(name, me))
    o.parent, o.location, o.rotation_euler = parent, loc, rot
    me.materials.append(m)
    b = o.modifiers.new("bev", "BEVEL")
    b.width, b.segments = depth * 0.4, 2
    return o


# ---------------------------------------------------------------- materials
def mat(name, col, rough=0.5, metal=0.0, coat=0.0):
    if name in _MC:
        return _MC[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    _MC[name] = m
    return m


def _nodes(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")


def emis(name, col, s):
    m, nt, out = _nodes(name)
    e = nt.nodes.new("ShaderNodeEmission")
    e.inputs["Color"].default_value = (*col, 1)
    e.inputs["Strength"].default_value = s
    nt.links.new(e.outputs[0], out.inputs["Surface"])
    return m


def fx(name, col, s, kind="hull", blend=0.45, alpha=None):
    """hull: inverted-hull neon outline; ghost: fresnel see-through; flat: emission*alpha.
    Every fx material has a 'vis' multiplier (0 = invisible) for keyframing."""
    m, nt, out = _nodes(name)
    mix = nt.nodes.new("ShaderNodeMixShader")
    tr = nt.nodes.new("ShaderNodeBsdfTransparent")
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (*col, 1)
    em.inputs["Strength"].default_value = s
    mul = nt.nodes.new("ShaderNodeMath")
    mul.operation = "MULTIPLY"
    mul.inputs[1].default_value = 0.0
    if kind == "hull":
        nt.links.new(nt.nodes.new("ShaderNodeNewGeometry").outputs["Backfacing"], mul.inputs[0])
    elif kind == "ghost":
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = blend
        nt.links.new(lw.outputs["Facing"], mul.inputs[0])
    else:
        mul.inputs[0].default_value = alpha if alpha is not None else 1.0
        mul.inputs[1].default_value = 1.0
    nt.links.new(mul.outputs[0], mix.inputs[0])
    nt.links.new(tr.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs["Surface"])
    m["vis"] = mul.name
    return m


def phmat(aid, scale=1.0, tint=None):
    m = ph.texture_material(aid, "1k", scale)
    nt = m.node_tree
    tc = next(n for n in nt.nodes if n.type == "TEX_COORD")
    mp = next(n for n in nt.nodes if n.type == "MAPPING")
    for lk in list(nt.links):
        if lk.from_node == tc:
            nt.links.remove(lk)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    for n in nt.nodes:
        if n.type == "TEX_IMAGE":
            n.projection, n.projection_blend = "BOX", 0.3
    if tint:
        b = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
        if b.inputs["Base Color"].links:
            src = b.inputs["Base Color"].links[0].from_socket
            vm = nt.nodes.new("ShaderNodeVectorMath")
            vm.operation = "MULTIPLY"
            vm.inputs[1].default_value = tint
            nt.links.new(src, vm.inputs[0])
            nt.links.new(vm.outputs[0], b.inputs["Base Color"])
    return m


def kin(sock, keys):
    for f, v in keys:
        sock.default_value = v
        sock.keyframe_insert("default_value", frame=max(1, f))


def vis(m, keys):
    kin(m.node_tree.nodes[m["vis"]].inputs[1], keys)


def on_at(m, t, dur=0.12):
    vis(m, [(1, 0.0), (F(t), 0.0), (F(t + dur), 1.0)])


def glow(m, keys):
    kin(next(n for n in m.node_tree.nodes if n.type == "EMISSION").inputs["Strength"], keys)


def hull(o, m, th=0.012):
    h = link(o.copy())
    h.parent = o
    h.location, h.rotation_euler, h.scale = (0, 0, 0), (0, 0, 0), (1, 1, 1)
    h.matrix_parent_inverse.identity()
    for s in h.material_slots:
        s.link, s.material = "OBJECT", m
    d = h.modifiers.new("hull", "DISPLACE")
    d.strength, d.mid_level = th, 0.0
    for a in ("visible_shadow", "visible_diffuse", "visible_glossy", "visible_transmission"):
        setattr(h, a, False)
    return h


# ---------------------------------------------------------------- animation helpers
def kscale(o, keys):
    for f, s in sorted(keys):
        o.scale = (s, s, s)
        o.keyframe_insert("scale", frame=max(1, f))


def shows(o, spans, s=1.0, pop=True):
    keys = [(1, 0.0)]
    for t0, t1 in spans:
        f0, f1 = F(t0), F(t1)
        if f0 > 1:
            keys.append((f0 - 1, 0.0))
        if pop and f1 - f0 > 12:
            keys += [(f0, 0.3 * s), (f0 + 5, 1.12 * s), (f0 + 9, s)]
        else:
            keys.append((f0, s))
        keys += [(f1 - 1, s), (f1, 0.0)]
    kscale(o, keys)


def krot(o, axis, keys):
    for f, deg in keys:
        o.rotation_euler[axis] = rad(deg)
        o.keyframe_insert("rotation_euler", index=axis, frame=max(1, f))


def face_cam(o):
    c = o.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = G["cam"], "TRACK_Z", "UP_Y"


def fcurves(idb):
    ad = idb.animation_data
    if not ad or not ad.action:
        return []
    try:
        from bpy_extras import anim_utils
        cb = anim_utils.action_get_channelbag_for_slot(ad.action, ad.action_slot)
        return list(cb.fcurves) if cb else []
    except Exception:
        return list(getattr(ad.action, "fcurves", []))


# ---------------------------------------------------------------- camera
def camera_rig(scene):
    G["shk"] = shk = empty("SHAKE")
    G["aim"] = empty("AIM")
    cd = bpy.data.cameras.new("CAM")
    cd.sensor_fit, cd.sensor_width, cd.clip_start = "HORIZONTAL", 36, 0.01
    cd.dof.use_dof = True
    cam = link(bpy.data.objects.new("CAM", cd))
    cam.parent = shk
    c = cam.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = G["aim"], "TRACK_NEGATIVE_Z", "UP_Y"
    scene.camera = cam
    G["cam"], G["cd"] = cam, cd
    shk.location = (0, 0, 0)
    shk.keyframe_insert("location", frame=1)


def shot(t0, t1, p0, p1, a0, a1, lens=(35, 35), fstop=2.8, focus=None):
    cam, aim, cd = G["cam"], G["aim"], G["cd"]
    for f, p, a, ln in ((F(t0), p0, a0, lens[0]), (F(t1) - 1, p1, a1, lens[1])):
        cam.location = p
        cam.keyframe_insert("location", frame=f)
        aim.location = a
        aim.keyframe_insert("location", frame=f)
        cd.lens = ln
        cd.keyframe_insert("lens", frame=f)
        cd.dof.focus_distance = focus or (Vector(p) - Vector(a)).length
        cd.dof.keyframe_insert("focus_distance", frame=f)
        cd.dof.aperture_fstop = fstop
        cd.dof.keyframe_insert("aperture_fstop", frame=f)


def shake(t, dur=0.3, amp=0.02):
    shk, f, n = G["shk"], F(t), int(dur * G["fps"])
    shk.location = (0, 0, 0)
    shk.keyframe_insert("location", frame=max(1, f - 1))
    for i in range(0, n + 1, 2):
        k = (1 - i / n) * amp
        shk.location = (R.uniform(-k, k), R.uniform(-k, k), R.uniform(-k, k)) if i < n else (0, 0, 0)
        shk.keyframe_insert("location", frame=f + i)


# ---------------------------------------------------------------- people (Tier B)
def person(name, P, loc, rotz=0.0, sit=False, lean=0.0, over=None):
    M = {k: over or mat(f"{name}_{k}", *v) for k, v in P["mats"].items()}
    root = empty(name, loc, rot=(0, 0, rotz))
    parts = []

    def pt(kind, dims, lc, m, par, rot=(0, 0, 0), sub=1, bevel=0.0):
        o = prim(kind, dims, lc, rot, M[m], par, sub=sub, bevel=bevel)
        parts.append(o)
        return o

    hz = 0.52 if sit else 0.92
    for sx in (-1, 1):
        x = 0.1 * sx
        if sit:
            pt("C", (0.078, 0.078, 0.23), (x, -0.21, hz), "legs", root, (rad(90), 0, 0))
            pt("C", (0.07, 0.07, 0.23), (x, -0.43, 0.27), "legs", root)
            pt("B", (0.055, 0.12, 0.04), (x, -0.5, 0.04), "shoe", root, sub=2, bevel=0.02)
        else:
            pt("C", (0.075, 0.075, 0.43), (x, 0, 0.5), "legs", root)
            pt("B", (0.055, 0.12, 0.04), (x, -0.04, 0.04), "shoe", root, sub=2, bevel=0.02)
    pt("S", (0.2, 0.13, 0.12), (0, 0, hz), "legs", root)
    sp = empty(name + "_spine", (0, 0, hz), root, (rad(lean), 0, 0))
    pt("B", (0.2, 0.12, 0.28), (0, 0, 0.3), "top", sp, sub=2, bevel=0.07)
    pt("C", (0.075, 0.075, 0.03), (0, 0, 0.58), "shirt", sp)
    pt("C", (0.05, 0.05, 0.05), (0, 0, 0.62), "skin", sp)
    if "tie" in M:
        pt("B", (0.026, 0.012, 0.16), (0, -0.122, 0.4), "tie", sp, sub=1, bevel=0.008)
    hd = empty(name + "_head", (0, 0, 0.62), sp)
    pt("S", (0.112, 0.122, 0.138), (0, 0, 0.14), "skin", hd)
    pt("S", (0.02, 0.028, 0.026), (0, -0.122, 0.13), "skin", hd)
    eyes = empty(name + "_eyes", (0, 0, 0), hd)
    for sx in (-1, 1):
        x = 0.045 * sx
        pt("S", (0.018, 0.03, 0.038), (0.112 * sx, 0.005, 0.14), "skin", hd)
        pt("S", (0.027, 0.02, 0.027), (x, -0.098, 0.168), "eye", hd)
        pt("S", (0.015, 0.01, 0.015), (x, -0.115, 0.168), "iris", eyes)
        pt("B", (0.03, 0.008, 0.007), (x, -0.112, 0.214), "hair", hd, (0, sx * P.get("brow", 0.0), 0), sub=0)
        if P.get("glasses"):
            pt("T", (0.031, 0.0045), (x, -0.124, 0.168), "metal", hd, (rad(90), 0, 0), sub=0)
    if P.get("glasses"):
        pt("C", (0.004, 0.004, 0.012), (0, -0.126, 0.172), "metal", hd, (0, rad(90), 0), sub=0)
    pt("S", (0.028, 0.008, 0.006), (0, -0.118, 0.072), "lip", hd)
    pt("S", (0.122, 0.13, 0.085), (0, 0.03, 0.235), "hair", hd)
    pt("S", (0.118, 0.1, 0.11), (0, 0.04, 0.16), "hair", hd)
    J = {"root": root, "spine": sp, "head": hd, "eyes": eyes, "parts": parts}
    for sx in (-1, 1):
        sh = empty(f"{name}_sh{sx}", (0.25 * sx, 0, 0.53), sp, (0, -sx * rad(7), 0))
        pt("S", (0.066, 0.066, 0.066), (0, 0, 0), "top", sh)
        pt("C", (0.056, 0.056, 0.15), (0, 0, -0.15), "sleeve", sh)
        el = empty(f"{name}_el{sx}", (0, 0, -0.3), sh)
        pt("C", (0.048, 0.048, 0.135), (0, 0, -0.135), "sleeve", el)
        pt("S", (0.04, 0.03, 0.06), (0, 0, -0.31), "skin", el)
        J[f"sh{sx}"], J[f"el{sx}"] = sh, el
    return J


def hull_all(J, m, th=0.012):
    for o in J["parts"]:
        if size(o) >= 0.1:
            hull(o, m, th)


AST = {"brow": 0.32, "glasses": True, "mats": {
    "skin": ((0.42, 0.26, 0.17), 0.45), "hair": ((0.025, 0.02, 0.018), 0.55), "top": ((0.02, 0.3, 0.31), 0.8),
    "sleeve": ((0.85, 0.85, 0.82), 0.6), "shirt": ((0.85, 0.85, 0.82), 0.6), "legs": ((0.08, 0.08, 0.09), 0.7),
    "shoe": ((0.05, 0.03, 0.02), 0.3), "tie": ((0.75, 0.48, 0.05), 0.5), "eye": ((0.9, 0.9, 0.88), 0.15),
    "iris": ((0.06, 0.03, 0.015), 0.1), "lip": ((0.3, 0.13, 0.1), 0.5), "metal": ((0.1, 0.08, 0.06), 0.3)}}
VIC = {"brow": 0.0, "mats": {
    "skin": ((0.72, 0.52, 0.42), 0.45), "hair": ((0.55, 0.55, 0.56), 0.6), "top": ((0.03, 0.05, 0.14), 0.6),
    "sleeve": ((0.03, 0.05, 0.14), 0.6), "shirt": ((0.88, 0.88, 0.86), 0.6), "legs": ((0.03, 0.05, 0.14), 0.6),
    "shoe": ((0.02, 0.02, 0.02), 0.25), "tie": ((0.7, 0.5, 0.1), 0.4), "eye": ((0.9, 0.9, 0.88), 0.15),
    "iris": ((0.05, 0.1, 0.15), 0.1), "lip": ((0.45, 0.25, 0.22), 0.5)}}


# ---------------------------------------------------------------- set
def light(kind, loc, energy, col, size=0.1, rot=(0, 0, 0), name="L"):
    ld = bpy.data.lights.new(name, kind)
    ld.energy, ld.color = energy, col
    if kind == "AREA":
        ld.shape = "RECTANGLE"
        ld.size, ld.size_y = size
    elif kind in ("POINT", "SPOT"):
        ld.shadow_soft_size = size
    o = link(bpy.data.objects.new(name, ld))
    o.location, o.rotation_euler = loc, rot
    o.visible_camera = False
    return o


def build_set():
    walnut = phmat("american_walnut_veneer", 1.2)
    plaster = phmat("painted_plaster_wall", 0.6, tint=(0.36, 0.035, 0.055))
    parquet = phmat("herringbone_parquet", 0.7)
    planks = phmat("dark_wooden_planks", 0.6, tint=(0.6, 0.45, 0.4))
    leather = phmat("leather_red_03", 2.0)
    rugm = phmat("fabric_pattern_07", 1.0, tint=(0.3, 0.1, 0.08))
    gold = mat("gold", (1.0, 0.7, 0.28), 0.22, metal=1.0)
    dark = mat("dark", (0.04, 0.035, 0.035), 0.5)
    ceil = mat("ceiling", (0.12, 0.03, 0.035), 0.9)
    G.update(gold=gold, walnut=walnut, dark=dark)
    # floors + ceilings
    box(-3, 3, 0, 5, -0.05, 0, parquet)
    box(-4, 4, -2.4, 0, -0.05, 0, planks)
    box(-3.1, 3.1, -0.1, 5.1, 3.0, 3.1, ceil)
    box(-4.1, 4.1, -2.5, -0.05, 3.0, 3.1, ceil)
    # office walls (door hole x -0.5..0.5 z<2.2, window hole x -1.6..1.6 z 0.9..2.6)
    for b in ((-3.075, -0.5, -0.075, 0.075, 0, 3), (0.5, 3.075, -0.075, 0.075, 0, 3), (-0.5, 0.5, -0.075, 0.075, 2.2, 3),
              (-3.075, -1.6, 4.925, 5.075, 0, 3), (1.6, 3.075, 4.925, 5.075, 0, 3), (-1.6, 1.6, 4.925, 5.075, 0, 0.9),
              (-1.6, 1.6, 4.925, 5.075, 2.6, 3), (-3.075, -2.925, 0, 5, 0, 3), (2.925, 3.075, 0, 5, 0, 3),
              (-4.075, 4.075, -2.475, -2.325, 0, 3), (-4.075, -3.925, -2.4, 0, 0, 3), (3.925, 4.075, -2.4, 0, 0, 3)):
        box(*b, plaster)
    # baseboards + door casing
    for b in ((-2.92, -0.6, 0.075, 0.095, 0, 0.12), (0.6, 2.92, 0.075, 0.095, 0, 0.12), (-2.92, 2.92, 4.905, 4.925, 0, 0.12),
              (-3.9, -0.6, -2.325, -2.305, 0, 0.12), (0.6, 3.9, -2.325, -2.305, 0, 0.12)):
        box(*b, walnut)
    for y0, y1 in ((-0.095, -0.075), (0.075, 0.095)):
        box(-0.6, -0.5, y0, y1, 0, 2.3, walnut)
        box(0.5, 0.6, y0, y1, 0, 2.3, walnut)
        box(-0.6, 0.6, y0, y1, 2.2, 2.3, walnut)
    G["strike"] = box(0.494, 0.5, -0.02, 0.02, 1.1, 1.22, gold)
    # window mullions + night city
    for x in (-1.6, -0.53, 0.53, 1.6):
        box(x - 0.03, x + 0.03, 4.94, 5.0, 0.9, 2.6, gold)
    for z in (0.9, 1.75, 2.6):
        box(-1.6, 1.6, 4.94, 5.0, z - 0.03, z + 0.03, gold)
    city, nt, out = _nodes("city")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Color1"].default_value = (1.0, 0.62, 0.28, 1)
    br.inputs["Color2"].default_value = (0.01, 0.015, 0.05, 1)
    br.inputs["Mortar"].default_value = (0.004, 0.006, 0.02, 1)
    br.inputs["Scale"].default_value = 2.5
    br.offset, br.squash = 0.0, 1.0
    br.inputs["Mortar Size"].default_value = 0.04
    tc = nt.nodes.new("ShaderNodeTexCoord")
    nt.links.new(tc.outputs["Object"], br.inputs["Vector"])
    em = nt.nodes.new("ShaderNodeEmission")
    em.inputs["Strength"].default_value = 1.6
    nt.links.new(br.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    c = box(-14, 14, 9.0, 9.05, -4, 14, city)
    c.visible_diffuse = c.visible_shadow = False
    # desk, lamp, chair, rug, bookcase
    box(-1, 1, 3.0, 3.9, 0.72, 0.78, walnut, bevel=0.01)
    box(-1, -0.55, 3.05, 3.85, 0, 0.72, walnut)
    box(0.55, 1, 3.05, 3.85, 0, 0.72, walnut)
    box(-0.55, 0.55, 3.02, 3.06, 0.3, 0.72, walnut)
    for x0 in (-0.98, 0.57):
        for z in (0.2, 0.42, 0.62):
            box(x0 + 0.04, x0 + 0.37, 3.035, 3.05, z - 0.06, z + 0.06, walnut)
            prim("S", (0.015, 0.012, 0.015), (x0 + 0.205, 3.03, z), m=gold)
    box(-0.45, 0.45, 3.15, 3.6, 0.78, 0.785, mat("pad", (0.03, 0.07, 0.04), 0.4))
    paper = mat("paper", (0.9, 0.86, 0.76), 0.7)
    box(0.5, 0.75, 3.2, 3.5, 0.78, 0.79, paper)
    prim("C", (0.075, 0.075, 0.008), (-0.65, 3.4, 0.79), m=gold)
    prim("C", (0.01, 0.01, 0.17), (-0.65, 3.4, 0.96), m=gold)
    prim("K", (0.12, 0.05, 0.13), (-0.65, 3.4, 1.16), m=gold)
    prim("S", (0.03, 0.03, 0.03), (-0.65, 3.4, 1.12), m=emis("bulb", (1.0, 0.78, 0.45), 12))
    light("POINT", (-0.65, 3.4, 1.09), 55, (1.0, 0.72, 0.4), 0.03, name="lamp")
    box(-0.32, 0.32, 4.0, 4.55, 0.4, 0.5, leather, bevel=0.03)
    box(-0.32, 0.32, 4.52, 4.64, 0.5, 1.4, leather, bevel=0.04)
    prim("C", (0.035, 0.035, 0.2), (0, 4.3, 0.2), m=dark)
    prim("C", (0.3, 0.3, 0.015), (0, 4.3, 0.03), m=dark)
    box(-1.9, 1.9, 2.1, 4.7, 0, 0.012, rugm)
    box(2.55, 2.92, 1.4, 3.6, 0, 2.3, walnut)
    book = [mat("b1", (0.35, 0.04, 0.05), 0.6), mat("b2", (0.6, 0.45, 0.15), 0.5), mat("b3", (0.04, 0.06, 0.15), 0.6),
            mat("b4", (0.75, 0.7, 0.6), 0.7), mat("b5", (0.08, 0.18, 0.1), 0.6)]
    for z in (0.08, 0.58, 1.08, 1.58):
        box(2.5, 2.56, 1.45, 3.55, z, z + 0.04, walnut)
        y = 1.5
        while y < 3.45:
            w = R.uniform(0.03, 0.07)
            h = R.uniform(0.28, 0.42)
            box(2.6, 2.86, y, y + w, z + 0.04, z + 0.04 + h, R.choice(book))
            y += w + 0.004
    # door (hinge at x=-0.5, opens into the office)
    hg = empty("HINGE", (-0.5, 0, 0))
    box(0.01, 0.99, -0.025, 0.025, 0.0, 2.19, walnut, parent=hg)
    wd = phmat("american_walnut_veneer", 1.2, tint=(0.7, 0.6, 0.55))
    for y in (-0.03, 0.03):
        for z0, z1 in ((0.15, 1.0), (1.25, 2.05)):
            box(0.15, 0.85, y - 0.006, y + 0.006, z0, z1, wd, parent=hg, bevel=0.01)
    for s in (-1, 1):
        prim("S", (0.03, 0.03, 0.03), (0.88, s * 0.075, 1.0), m=gold, parent=hg)
        prim("C", (0.012, 0.012, 0.025), (0.88, s * 0.045, 1.0), (rad(90), 0, 0), gold, hg)
    prim("C", (0.02, 0.02, 0.004), (0.88, -0.03, 1.16), (rad(90), 0, 0), gold, hg)
    box(0.877, 0.883, -0.036, -0.033, 1.145, 1.17, dark, parent=hg)
    G["tbase"] = prim("C", (0.024, 0.024, 0.005), (0.88, 0.03, 1.16), (rad(90), 0, 0), gold, hg)
    G["tbar"] = box(0.857, 0.903, 0.033, 0.05, 1.153, 1.167, gold, parent=hg, bevel=0.003)
    G["hinge"] = hg
    light("POINT", (-0.95, 1.15, 1.45), 14, (1.0, 0.75, 0.5), 0.05, name="lockfill")
    # clock on the INSIDE face of the door wall: invisible from the hallway
    ck = empty("CLOCK", (1.8, 0.12, 2.15), rot=(0, 0, math.pi))
    prim("T", (0.262, 0.024), (0, -0.01, 0), (rad(90), 0, 0), gold, ck)
    prim("C", (0.258, 0.258, 0.025), (0, 0.02, 0), (rad(90), 0, 0), walnut, ck)
    prim("C", (0.245, 0.245, 0.003), (0, -0.004, 0), (rad(90), 0, 0), mat("face", (0.92, 0.88, 0.78), 0.35, coat=0.6), ck)
    for i in range(12):
        a, big = rad(30 * i), i % 3 == 0
        prim("B", (0.009 if big else 0.005, 0.002, 0.026 if big else 0.016), (0.205 * math.sin(a), -0.008, 0.205 * math.cos(a)),
             (0, a, 0), dark, ck, smooth=False)

    def hand(deg, h, w, m, y):
        p = empty("clockhand", (0, y, 0), ck, (0, rad(deg), 0))
        prim("B", (w, 0.002, h), (0, 0, h * 0.8), m=m, parent=p, smooth=False)
        return p

    hand(275, 0.075, 0.009, dark, -0.011)
    hand(60, 0.1, 0.006, dark, -0.014)
    G["sec"] = hand(192, 0.11, 0.0025, mat("redpaint", (0.7, 0.02, 0.02), 0.4), -0.017)
    prim("C", (0.014, 0.014, 0.004), (0, -0.02, 0), (rad(90), 0, 0), gold, ck)
    G["clkring"] = prim("T", (0.232, 0.006), (0, -0.012, 0), (rad(90), 0, 0), G["neonG_clk"], ck)
    G["clock"] = ck
    # key in the victim's left jacket pocket
    kp = empty("KEY", (0.2, 4.3, 0.585))
    box(-0.012, 0.004, -0.06, 0.06, -0.02, 0.025, mat("pocket", (0.02, 0.035, 0.1), 0.6), parent=kp)
    G["keyparts"] = [prim("C", (0.004, 0.004, 0.028), (0.008, 0, 0.03), m=gold, parent=kp),
                     prim("T", (0.013, 0.0035), (0.008, 0, 0.07), (0, rad(90), 0), gold, kp)]
    # lights
    light("AREA", (0, 2.5, 2.92), 90, (1.0, 0.55, 0.5), (3, 2), name="officefill")
    light("AREA", (0, 4.85, 1.75), 220, (0.45, 0.6, 1.0), (3, 1.7), (rad(-90), 0, 0), name="moon")
    G["redlight"] = light("POINT", (0.5, 4.7, 1.5), 0, (1.0, 0.06, 0.04), 0.1, name="danger")
    sp = light("SPOT", (1.1, 1.5, 2.85), 70, (1.0, 0.8, 0.55), 0.05, name="clockspot")
    sp.data.spot_size = rad(35)
    c = sp.constraints.new("TRACK_TO")
    c.target, c.track_axis, c.up_axis = ck, "TRACK_NEGATIVE_Z", "UP_Y"
    light("AREA", (0, -1.2, 2.92), 60, (1.0, 0.6, 0.45), (5, 1.2), name="hallfill")
    shade = emis("sconce", (1.0, 0.7, 0.4), 5)
    for x, y in ((-2.0, -2.3), (2.0, -2.3), (-1.3, -0.12), (1.3, -0.12)):
        yy = y + (0.03 if y < -1 else -0.03)
        prim("C", (0.06, 0.06, 0.09), (x, yy, 2.05), m=shade)
        box(x - 0.05, x + 0.05, y - 0.01, y + 0.01, 1.9, 2.2, gold)
        light("POINT", (x, y + (0.15 if y < -1 else -0.15), 2.0), 40, (1.0, 0.7, 0.42), 0.05, name="sconceL")


def build_blueprint():
    cyan = emis("bp_bg", (0.0, 0.33, 0.45), 1.0)
    white = mat("bp_white", (0.85, 0.9, 0.93), 0.65)
    pale = mat("bp_pale", (0.62, 0.78, 0.84), 0.7)
    tan = mat("bp_tan", (0.75, 0.6, 0.45), 0.6)
    box(BX - 40, BX + 40, -40, 40, -0.3, -0.2, cyan)
    box(BX - 40, BX + 40, 16, 16.2, -0.3, 40, cyan)
    box(BX - 16.2, BX - 16, -40, 40, -0.3, 40, cyan)
    box(BX - 3, BX + 3, 0, 5, -0.2, 0.04, white)
    box(BX - 4, BX + 4, -2.4, 0, -0.2, 0.02, pale)
    for x0, x1, y0, y1 in ((-3.075, -0.5, -0.075, 0.075), (0.5, 3.075, -0.075, 0.075), (-3.075, 3.075, 4.925, 5.075),
                           (-3.075, -2.925, 0, 5), (2.925, 3.075, 0, 5), (-4.075, 4.075, -2.475, -2.325),
                           (-4.075, -3.925, -2.4, 0), (3.925, 4.075, -2.4, 0)):
        box(BX + x0, BX + x1, y0, y1, 0, 0.45, white)
    box(BX - 1, BX + 1, 3.0, 3.9, 0, 0.3, tan)
    box(BX - 0.32, BX + 0.32, 4.05, 4.6, 0, 0.2, tan)
    box(BX - 0.56, BX - 0.5, 0.05, 1.0, 0, 0.4, tan)
    B = {}
    for key, cx, cy, segs, m in (("off", 0, 2.5, ((-2.9, 2.9, 0.1, 0.1), (-2.9, 2.9, 4.9, 4.9), (-2.9, -2.9, 0.1, 4.9), (2.9, 2.9, 0.1, 4.9)), G["neonR"]),
                                 ("hal", 0, -1.2, ((-3.9, 3.9, -0.12, -0.12), (-3.9, 3.9, -2.3, -2.3), (-3.9, -3.9, -2.3, -0.12), (3.9, 3.9, -2.3, -0.12)), G["neonG"])):
        e = B[key] = empty("bp_" + key, (BX + cx, cy, 0))
        for x0, x1, y0, y1 in segs:
            box(x0 - cx - 0.025, x1 - cx + 0.025, y0 - cy - 0.025, y1 - cy + 0.025, 0.47, 0.52, m, parent=e)
    B["adot"] = prim("C", (0.2, 0.2, 0.03), (BX + 0.9, -0.8, 0.1), m=G["neonG"])
    B["vdot"] = prim("C", (0.2, 0.2, 0.03), (BX, 3.5, 0.34), m=G["neonR"])
    foot = emis("foot", (1, 1, 1), 2.5)
    B["steps"] = []
    for i in range(9):
        s = i / 8
        x, y = -2.6 + 2.95 * s, -1.75 + 1.3 * s
        o = prim("S", (0.06, 0.11, 0.012), (BX + x + (0.08 if i % 2 else -0.08), y, 0.05), (0, 0, rad(-66)), foot)
        B["steps"].append(o)
    B["thresh"] = box(BX - 0.5, BX + 0.5, -0.13, -0.09, 0.08, 0.13, G["neonR"])
    B["mark"] = prim("C", (0.16, 0.16, 0.02), (BX + 1.8, 0.1, 0.3), (rad(90), 0, 0), G["neonG"])
    a, h = Vector((BX + 0.9, -0.8, 0.3)), Vector((BX + 1.625, -0.075, 0.316))
    piv = B["laser"] = empty("laser", tuple(a))
    piv.rotation_euler = (h - a).to_track_quat("Z", "Y").to_euler()
    ln = (h - a).length
    prim("C", (0.03, 0.03, ln / 2), (0, 0, ln / 2), m=G["neonG"], parent=piv)
    x = B["x"] = empty("redX", (BX + 1.6, -0.2, 0.45))
    face_cam(x)
    for r in (45, -45):
        prim("B", (0.22, 0.04, 0.02), (0, 0, 0), (0, 0, rad(r)), G["neonR"], x, smooth=False)
    sun = light("SUN", (BX, 0, 20), 2.4, (1, 1, 1), name="bp_sun")
    sun.data.angle = rad(8)
    return B


# ---------------------------------------------------------------- icons
def ring(r, th, m, loc, parent=None):
    return prim("T", (r, th), loc, (0, 0, 0), m, parent)


def no_icon(name, loc, r, m, parent=None, clock_inside=False):
    g = empty(name, loc, parent)
    if parent is None:
        face_cam(g)
    ring(r, r * 0.1, m, (0, 0, 0), g)
    prim("B", (r * 0.92, r * 0.09, r * 0.05), (0, 0, 0.005), (0, 0, rad(45)), m, g, smooth=False)
    if clock_inside:
        w = emis("iconW", (1, 1, 1), 3)
        ring(r * 0.55, r * 0.06, w, (0, 0, -0.002), g)
        prim("B", (r * 0.04, r * 0.3, r * 0.03), (0, r * 0.25, -0.002), m=w, parent=g, smooth=False)
        prim("B", (r * 0.22, r * 0.04, r * 0.03), (r * 0.2, 0, -0.002), m=w, parent=g, smooth=False)
    return g


def qmark(name, loc, size_, m, parent=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body, cu.font, cu.size, cu.extrude = "?", G["font"], size_, size_ * 0.06
    cu.align_x, cu.align_y = "CENTER", "CENTER"
    cu.materials.append(m)
    o = link(bpy.data.objects.new(name, cu))
    o.parent, o.location = parent, loc
    if parent is None:
        face_cam(o)
    return o


# ---------------------------------------------------------------- first-person rigs
def fp_rig(name, loc):
    cam = G["cam"]
    h = empty(name, loc, cam, (rad(8), rad(-10), rad(-6)))
    glove = mat("glove", (0.02, 0.018, 0.016), 0.35, coat=0.3)
    coat = mat("coat", (0.05, 0.05, 0.055), 0.8)
    q = Vector((0.45, -0.7, 0.55)).normalized()
    prim("C", (0.042, 0.042, 0.14), tuple(q * 0.15), q.to_track_quat("Z", "Y").to_euler(), coat, h, sub=1)
    prim("B", (0.038, 0.034, 0.02), (0, 0, 0), m=glove, parent=h, sub=2, bevel=0.012)
    prim("S", (0.012, 0.012, 0.028), (-0.03, 0.012, 0.014), (0, rad(35), 0), glove, h)
    for i in range(4):
        prim("C", (0.0105, 0.0105, 0.012), (-0.022 + i * 0.015, -0.03, 0.018), (rad(90), 0, 0), glove, h, sub=1)
    return h


# ---------------------------------------------------------------- captions + compositor
def font():
    try:
        return bpy.data.fonts.load(ph._download(FONT_URL))
    except Exception as e:  # fall back to a system bold sans, then Blender's built-in
        print("WARN font download failed:", e)
        p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
        return bpy.data.fonts.load(p) if os.path.exists(p) else bpy.data.fonts.load("<builtin>")


CLUE = {"key", "pocket", "hallway", "inside", "clock", "nineten", "know"}
DANGER = {"dead", "locked", "gunshot"}


def captions(main, W, D):
    cap = bpy.data.scenes.new("CAP")
    try:
        cap.render.engine = "CYCLES"
    except TypeError as e:
        print("WARN", e)
    cap.cycles.samples, cap.cycles.use_denoising, cap.cycles.device = 16, False, "CPU"
    cap.render.film_transparent = True
    cap.render.resolution_x, cap.render.resolution_y = 1080, 1920
    cap.frame_start, cap.frame_end, cap.render.fps = main.frame_start, main.frame_end, main.render.fps
    cap.world = bpy.data.worlds.new("capw")
    cd = bpy.data.cameras.new("capcam")
    cd.type, cd.ortho_scale = "ORTHO", 1.92
    cc = bpy.data.objects.new("capcam", cd)
    cap.collection.objects.link(cc)
    cc.location = (0, 0, 5)
    cap.camera = cc
    white, green, red = emis("capW", (1, 1, 1), 6.0), emis("capG", (0.25, 1, 0.3), 3.0), emis("capR", (1, 0.12, 0.08), 3.0)
    black = emis("capK", (0, 0, 0), 0.0)
    shadow = fx("capS", (0, 0, 0), 0.0, "flat", alpha=0.55)
    edge = emis("stopEdge", (1, 0.05, 0.03), 5.0)

    def text(body, sz, loc, mats, offset=0.0, fmt=None, parent=None):
        cu = bpy.data.curves.new("cap", "FONT")
        cu.body, cu.font, cu.size = body, G["font"], sz
        cu.align_x, cu.align_y, cu.offset = "CENTER", "CENTER", offset
        for m in mats:
            cu.materials.append(m)
        if fmt:
            for i, mi in enumerate(fmt):
                cu.body_format[i].material_index = mi
        o = bpy.data.objects.new("cap", cu)
        cap.collection.objects.link(o)
        o.location, o.parent = loc, parent
        return o

    def group(name, y, body, sz, fmt, glowy=False):
        g = bpy.data.objects.new(name, None)
        cap.collection.objects.link(g)
        g.location = (0, y, 0)
        text(body, sz, (0.006, -0.008, -0.003), [shadow], 0.012, parent=g)
        if glowy:
            text(body, sz, (0, 0, -0.001), [edge], 0.014, parent=g)
        else:
            text(body, sz, (0, 0, -0.001), [black], 0.012, parent=g)
        text(body, sz, (0, 0, 0), [white, green, red], 0.0, fmt, parent=g)
        return g

    # chunk the aligned words: 2-3 words, <= 14 characters, break at punctuation
    chunks, cur = [], []
    for i, w in enumerate(W):
        cur.append(w)
        nxt = W[i + 1] if i + 1 < len(W) else None
        length = len(" ".join(x["w"] for x in cur))
        if w["w"][-1] in ".?!," or len(cur) >= 3 or (nxt and length + 1 + len(nxt["w"]) > 14):
            chunks.append(cur)
            cur = []
    if cur:
        chunks.append(cur)
    for k, ch in enumerate(chunks):
        words = [x["w"].upper().rstrip(".,!") for x in ch]
        body = " ".join(words)
        fmt = []
        for j, w in enumerate(words):
            n = tl._n(w)
            fmt += [1 if n in CLUE else 2 if n in DANGER else 0] * len(w) + ([0] if j < len(words) - 1 else [])
        t0 = 0.0 if k == 0 else ch[0]["t0"]
        t1 = chunks[k + 1][0]["t0"] if k + 1 < len(chunks) else D
        if t1 - ch[-1]["t1"] > 0.6:
            t1 = ch[-1]["t1"] + 0.25
        g = group(f"cap{k:02d}", -0.42, body, 0.095, fmt)
        f0, f1 = F(t0), F(t1)
        keys = [(1, 0.0)] + ([(f0 - 1, 0.0)] if f0 > 1 else []) + [(f0, 0.86), (f0 + 4, 1.04), (f0 + 7, 1.0), (f1 - 1, 1.0), (f1, 0.0)]
        if k == 0:
            keys = [(1, 1.0), (f1 - 1, 1.0), (f1, 0.0)]
        kscale(g, keys)
    st = group("stopper", 0.6, "ONE DETAIL\nGIVES HIM AWAY", 0.105, None, glowy=True)
    kscale(st, [(1, 1.1), (F(0.15), 1.0), (F(3.95), 1.0), (F(4.0), 0.0)])
    return cap


def _setp(node, names, value):
    for nm in names:
        if hasattr(node, nm):
            try:
                setattr(node, nm, value)
                return True
            except Exception:
                pass
        s = node.inputs.get(nm) if hasattr(node.inputs, "get") else None
        if s is not None:
            try:
                s.default_value = value
                return True
            except Exception:
                pass
    return False


def compositor(scene, cap):
    try:
        tree = bpy.data.node_groups.new("COMP", "CompositorNodeTree")
        scene.compositing_node_group = tree
        new_api = True
    except Exception:
        scene.use_nodes = True
        tree = scene.node_tree
        tree.nodes.clear()
        new_api = False
    N, L = tree.nodes, tree.links
    rl = N.new("CompositorNodeRLayers")
    rl.scene = scene
    rc = N.new("CompositorNodeRLayers")
    rc.scene = cap
    gl = N.new("CompositorNodeGlare")
    ok = _setp(gl, ["glare_type"], "BLOOM") or _setp(gl, ["Type"], "Bloom") or _setp(gl, ["Type"], "BLOOM")
    _setp(gl, ["threshold", "Highlights Threshold", "Threshold"], 1.2)
    _setp(gl, ["mix", "Strength"], 0.7 if new_api else 0.0)
    ao = N.new("CompositorNodeAlphaOver")
    cols = [s for s in ao.inputs if s.type == "RGBA"]
    if new_api:
        tree.interface.new_socket(name="Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        out = N.new("NodeGroupOutput")
    else:
        out = N.new("CompositorNodeComposite")
    L.new(rl.outputs["Image"], gl.inputs["Image"])
    L.new(gl.outputs["Image"], cols[0])
    L.new(rc.outputs["Image"], cols[1])
    L.new(ao.outputs["Image"], out.inputs[0])
    print(f"COMP new_api={new_api} bloom={ok} glare_inputs={[s.name for s in gl.inputs]}")


# ---------------------------------------------------------------- build
def build(profile, fps):
    G["fps"] = fps
    _MC.clear()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "LINEAR"
    sc = bpy.context.scene
    proj = json.load(open(os.path.join(HERE, "project.json"), encoding="utf-8"))
    W = tl.load(HERE)
    D = float(proj["duration_s"])
    S = tl.shot_times(proj, W)
    sc.render.fps = fps
    sc.frame_start, sc.frame_end = 1, int(round(D * fps))
    sc.render.use_persistent_data = True
    try:
        sc.view_settings.view_transform = "AgX"
    except TypeError:
        pass
    for lk in ("AgX - Punchy", "Punchy"):
        try:
            sc.view_settings.look = lk
            break
        except TypeError:
            pass
    sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
    sc.cycles.transparent_max_bounces = 32
    sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces, sc.cycles.transmission_bounces = 2, 2, 2
    sc.cycles.volume_bounces, sc.cycles.sample_clamp_indirect = 0, 3.0
    ph.hdri_world(sc, "modern_buildings_night", "1k", strength=0.15)
    G["font"] = font()
    camera_rig(sc)
    G["neonR"], G["neonG"] = emis("neonR", (1.0, 0.02, 0.01), 5.0), emis("neonG", (0.05, 1.0, 0.12), 5.0)
    G["neonG_clk"] = emis("neonG_clk", (0.05, 1.0, 0.12), 4.0)
    build_set()
    B = build_blueprint()

    # ---- people
    V = person("VIC", VIC, (0, 4.25, 0), 0.0, sit=True, lean=55)
    for sx in (-1, 1):
        V[f"sh{sx}"].rotation_euler = (rad(-145), -sx * rad(7), 0)
        V[f"el{sx}"].rotation_euler = (0, sx * rad(78 if sx > 0 else 86), 0)
    V["head"].rotation_euler = (rad(15), 0, rad(65))
    A = person("AST", AST, (0.9, -0.8, 0), rad(-8))
    A["el-1"].rotation_euler = (rad(-100), 0, 0)
    phone = box(-0.036, 0.036, -0.04, -0.03, -0.395, -0.245, mat("phone", (0.02, 0.02, 0.025), 0.2, coat=1), parent=A["el-1"], bevel=0.004)
    box(-0.032, 0.032, -0.0412, -0.0405, -0.388, -0.252, emis("screen", (0.35, 0.6, 1.0), 2.0), parent=A["el-1"])
    gho = fx("ghost", (0.45, 0.9, 1.0), 4.0, "ghost", blend=0.55)
    GH = person("GHO", AST, (1.55, 0.75, 0), 0.0, over=gho)
    GH["head"].rotation_euler = (rad(-12), 0, 0)

    # ---- outlines (inverted hull)
    hR_v, hR_a, hR_l = fx("hullR_vic", (1, 0.02, 0.01), 6, "hull"), fx("hullR_ast", (1, 0.02, 0.01), 6, "hull"), fx("hullR_lock", (1, 0.02, 0.01), 6, "hull")
    hG_b, hG_k, hG_s = fx("hullG_badge", (0.05, 1, 0.12), 6, "hull"), fx("hullG_key", (0.05, 1, 0.12), 6, "hull"), fx("hullG_strike", (0.05, 1, 0.12), 6, "hull")
    hull_all(V, hR_v, 0.012)
    hull_all(A, hR_a, 0.01)
    hull(G["tbar"], hR_l, 0.004)
    hull(G["tbase"], hR_l, 0.004)
    hull(G["strike"], hG_s, 0.006)
    for o in G["keyparts"]:
        hull(o, hG_k, 0.003)

    # ---- first-person rigs + foreground shoulder
    fph = fp_rig("FPH", (0.01, -0.3, -0.29))
    s = star("badge", 7, 0.05, 0.03, 0.006, G["gold"], (0, 0.06, 0.0), fph)
    prim("C", (0.018, 0.018, 0.002), (0, 0.06, 0.007), m=mat("enamel", (0.02, 0.05, 0.2), 0.2, coat=1), parent=fph)
    hull(s, hG_b, 0.004)
    fpn = fp_rig("FPN", (0.02, -0.14, -0.33))
    nb = empty("nb", (0.0, 0.085, 0.0), fpn, (rad(-25), 0, rad(4)))
    box(-0.065, 0.065, -0.09, 0.09, -0.006, 0.0, mat("nbcover", (0.25, 0.05, 0.05), 0.5), parent=nb)
    box(-0.06, 0.06, -0.085, 0.085, 0.0, 0.004, mat("paper", (0.9, 0.86, 0.76)), parent=nb)
    ink = mat("ink", (0.08, 0.08, 0.12), 0.6)
    for i in range(9):
        w = R.uniform(0.04, 0.1)
        box(-0.05, -0.05 + w, 0.06 - i * 0.016, 0.0615 - i * 0.016, 0.004, 0.0046, ink, parent=nb)
    shoulder = prim("S", (0.13, 0.1, 0.13), (-0.17, -0.2, -0.26), m=mat("coat", (0.05, 0.05, 0.055)), parent=G["cam"])

    # ---- camera shots (cut on narration words)
    CLK, CLKH, LOCK = (1.8, 0.13, 2.15), (1.8, 0.13, 2.17), (-0.62, 0.873, 1.16)
    STRIKE, KEYP, AF, PH = (0.497, 0.0, 1.16), (0.2, 4.3, 0.62), (0.9, -0.88, 1.68), (0.573, -1.066, 1.26)

    def sh(n, *a, **k):
        shot(S[n][0], S[n][1], *a, **k)

    sh("clock_open", (1.8, 0.75, 2.15), (1.8, 0.63, 2.15), CLK, CLK, (45, 50), 4.0)
    sh("badge", (-0.25, -2.05, 1.62), (-0.15, -1.8, 1.6), (0.0, 0.0, 1.35), (0.0, 0.0, 1.3), (30, 32), 2.8, focus=0.36)
    sh("door", (0.2, -1.25, 1.55), (0.12, -0.7, 1.5), (0.0, 3.6, 0.95), (0.0, 3.6, 0.9), (30, 34), 3.2)
    sh("lock", (-1.1, 0.85, 1.22), (-1.03, 0.86, 1.19), LOCK, LOCK, (50, 55), 3.5)
    sh("entry", (0.05, -0.45, 1.3), (0.12, -0.38, 1.26), STRIKE, STRIKE, (40, 44), 3.0)
    sh("key_wide", (1.95, 2.55, 1.25), (1.75, 2.75, 1.15), (0.05, 3.95, 0.72), (0.08, 4.0, 0.7), (28, 30), 3.5)
    sh("key_macro", (0.62, 4.12, 0.72), (0.52, 4.18, 0.69), KEYP, KEYP, (50, 56), 3.0)
    sh("hero", (0.68, -1.68, 0.62), (0.7, -1.55, 0.68), (0.88, -0.82, 1.52), (0.88, -0.82, 1.56), (26, 28), 2.8)
    sh("gunshot", (0.15, -2.1, 1.45), (0.2, -2.0, 1.45), (0.5, -0.6, 1.4), (0.55, -0.6, 1.4), (32, 36), 3.2)
    sh("phone", (0.35, -1.7, 1.5), (0.4, -1.6, 1.47), PH, PH, (40, 45), 2.8)
    sh("plan_top", (BX + 0.3, 0.2, 9.5), (BX + 0.45, 0.5, 8.3), (BX + 0.3, 1.0, 0), (BX + 0.45, 1.05, 0), (40, 43), 11.0)
    sh("plan_steps", (BX - 1.7, -4.3, 2.7), (BX - 1.3, -3.9, 2.4), (BX + 0.1, -0.7, 0.1), (BX + 0.15, -0.6, 0.1), (32, 34), 8.0)
    sh("ots", (0.2, -2.2, 1.63), (0.25, -2.1, 1.62), AF, AF, (38, 42), 2.8)
    sh("clock_wall", (0.9, 1.75, 1.65), (1.25, 1.2, 1.85), CLK, CLK, (32, 36), 4.0)
    sh("clock_macro", (1.8, 0.58, 2.15), (1.8, 0.52, 2.15), CLKH, CLKH, (60, 66), 5.6)
    sh("notebook", (-0.35, -1.95, 1.62), (-0.32, -1.85, 1.6), (-0.3, -0.6, 0.9), (-0.3, -0.6, 0.88), (30, 30), 2.8, focus=0.36)
    sh("sightline", (BX + 3.0, -3.0, 2.4), (BX + 2.7, -2.7, 2.1), (BX + 1.3, -0.4, 0.25), (BX + 1.3, -0.4, 0.25), (30, 33), 8.0)
    sh("face", (0.8, -1.42, 1.42), (0.81, -1.36, 1.44), AF, AF, (45, 50), 2.4)
    sh("ghost", (0.1, 2.8, 1.9), (0.25, 2.5, 1.85), (1.5, 0.35, 1.45), (1.5, 0.35, 1.45), (26, 28), 4.0)
    sh("clock_end", (1.8, 0.63, 2.15), (1.8, 0.75, 2.15), CLK, CLK, (50, 45), 4.0)  # ends on frame 1's framing

    # ---- story animation
    t = S["door"][0] + 0.05
    krot(G["hinge"], 2, [(1, 0), (F(t), 0), (F(t + 0.18), 18), (F(t + 0.4), 72), (F(t + 0.65), 95)])
    rl = G["redlight"].data
    for f, e in ((1, 0), (F(t + 0.1), 0), (F(t + 0.4), 110)):
        rl.energy = e
        rl.keyframe_insert("energy", frame=f)
    on_at(hR_v, t + 0.3)
    shake(t + 0.45, 0.3, 0.015)
    gc = G["neonG_clk"]
    glow(gc, [(f, 2.5 if (f // 18) % 2 else 6.0) for f in range(1, F(D) + 1, 18)])
    krot(G["sec"], 1, [(f, 192 if (f // 12) % 2 else 197) for f in range(1, F(D) + 1, 12)])
    shows(fph, [S["badge"]], pop=False)
    for f, y in ((F(S["badge"][0]), -0.3), (F(S["badge"][0] + 0.28), -0.12), (F(S["badge"][1]) - 1, -0.11)):
        fph.location.y = y
        fph.keyframe_insert("location", index=1, frame=f)
    on_at(hG_b, S["badge"][0] + 0.15)
    on_at(hR_l, S["lock"][0])
    shows(qmark("qLock", (-0.78, 0.86, 1.3), 0.09, G["neonR"]), [(S["lock"][0] + 0.08, S["lock"][1])])
    on_at(hG_s, S["entry"][0])
    shows(no_icon("noForce", (0.3, -0.16, 1.33), 0.05, G["neonR"]), [(S["entry"][0] + 0.12, S["entry"][1])])
    on_at(hG_k, S["key_macro"][0])
    kr = ring(0.045, 0.003, G["neonG"], KEYP)
    face_cam(kr)
    shows(kr, [(S["key_macro"][0] + 0.1, S["key_macro"][1])])
    tg = S["gunshot"][0]
    for i in range(3):
        r = ring(0.25, 0.012, G["neonR"], (0.0, -0.15, 1.4))
        face_cam(r)
        f0 = F(tg + 0.05 + 0.12 * i)
        kscale(r, [(1, 0), (f0 - 1, 0), (f0, 0.3), (f0 + 30, 2.2), (f0 + 31, 0)])
    burst = star("burst", 8, 0.16, 0.07, 0.01, G["neonR"], (0.0, -0.2, 1.45))
    face_cam(burst)
    shows(burst, [(tg + 0.03, tg + 0.35)], pop=False)
    krot(A["head"], 0, [(1, 0), (F(tg + 0.05), 0), (F(tg + 0.12), -12), (F(tg + 0.5), -4), (F(tg + 0.9), 0)])
    shake(tg + 0.05, 0.3, 0.02)
    tp = S["phone"][0]
    pic = empty("phoneIcon", (PH[0], PH[1] - 0.04, PH[2] + 0.16))
    face_cam(pic)
    box(-0.032, 0.032, -0.058, 0.058, -0.004, 0.004, G["neonG"], parent=pic, bevel=0.012)
    box(-0.025, 0.025, -0.048, 0.048, 0.004, 0.006, mat("screenblack", (0.01, 0.01, 0.012), 0.3), parent=pic)
    shows(pic, [(tp + 0.08, S["phone"][1])])
    for i in range(2):
        r = ring(0.045, 0.003, G["neonG"], (0, 0, 0), pic)
        f0 = F(tp + 0.15 + 0.3 * i)
        kscale(r, [(1, 0), (f0 - 1, 0), (f0, 1.0), (f0 + 24, 2.6), (f0 + 25, 0)])
    tb = S["plan_top"][0]
    span_bp = (tb + 0.15, S["sightline"][1])
    shows(B["off"], [(tb + 0.15, S["plan_steps"][1]), (S["sightline"][0], S["sightline"][1])])
    shows(B["hal"], [(tb + 0.3, S["plan_steps"][1]), (S["sightline"][0], S["sightline"][1])])
    shows(B["adot"], [(tb + 0.4, span_bp[1])])
    shows(B["vdot"], [(tb + 0.5, span_bp[1])])
    ts = S["plan_steps"][0]
    for i, o in enumerate(B["steps"]):
        shows(o, [(ts + 0.05 + 0.07 * i, S["plan_steps"][1])], pop=False)
    shows(B["thresh"], [(ts + 0.6, S["plan_steps"][1])])
    to = S["ots"][0]
    shows(shoulder, [S["ots"]], pop=False)
    krot(A["sh1"], 0, [(1, 0), (F(to + 0.1), 0), (F(to + 0.4), -55), (F(S["ots"][1]) - 1, -58), (F(S["ots"][1]), 0)])
    shows(fpn, [S["notebook"]], pop=False)
    shows(no_icon("noClock", (0.0, 0.085, -0.42), 0.055, G["neonR"], G["cam"], clock_inside=True), [(S["notebook"][0] + 0.3, S["notebook"][1])])
    tl_ = S["sightline"][0]
    shows(B["mark"], [(tl_ + 0.05, S["sightline"][1])])
    lz = B["laser"]
    for f, z in ((1, 0.0), (F(tl_ + 0.1), 0.0), (F(tl_ + 0.45), 1.0)):
        lz.scale = (1, 1, z)
        lz.keyframe_insert("scale", frame=f)
    shows(B["x"], [(tl_ + 0.45, S["sightline"][1])])
    tf = S["face"][0]
    on_at(hR_a, tf + 0.1)
    drop = prim("S", (0.008, 0.006, 0.013), (0.085, -0.1, 0.21), m=mat("sweat", (0.7, 0.85, 0.95), 0.02, coat=1), parent=A["head"])
    shows(drop, [(tf + 0.15, D)])
    eyes = A["eyes"]
    for f, x in ((1, 0), (F(tf + 0.1), 0), (F(tf + 0.16), 0.008), (F(tf + 0.5), 0.008), (F(tf + 0.56), -0.007), (F(tf + 1.0), -0.007)):
        eyes.location.x = x
        eyes.keyframe_insert("location", index=0, frame=f)
    shake(tf + 0.05, 0.25, 0.008)
    tgh = S["ghost"][0]
    vis(gho, [(1, 0.0), (F(tgh), 0.0), (F(tgh + 0.12), 1.0)])
    shows(GH["root"], [(tgh, D)], pop=False)
    shows(qmark("qGhost", (1.55, 0.75, 2.12), 0.22, G["neonR"]), [(tgh + 0.1, S["ghost"][1])])

    # handheld drift on the shake rig (noise on top of shakes)
    for fc in fcurves(G["shk"]):
        md = fc.modifiers.new("NOISE")
        md.strength, md.scale, md.phase = 0.008, 28, R.uniform(0, 100)

    for o in bpy.data.objects:
        if o.type in ("MESH", "FONT") and o.material_slots and o.material_slots[0].material and \
                o.material_slots[0].material.name.startswith(("neon", "hull", "ghost", "foot")):
            o.visible_shadow = False

    cap = captions(sc, W, D)
    compositor(sc, cap)
    hook = [i * 0.5 for i in range(9)]
    mids = [round((a + b) / 2, 2) for a, b in S.values() if a >= 3.4]
    sc["draft_times"] = hook + mids + [round(D - 1 / fps, 3)]
    print(f"BUILD_OK objects={len(bpy.data.objects)} shots={len(S)} D={D} frames={sc.frame_end}")
