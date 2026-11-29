"""CONTENT-20261130-0001 "Sharks Older Than Trees" - type B explainer built to REFERENCE_12 / CLAUDE.md Section 15.

Bright cyan-sky look, one flowing camera per sequence (follow-the-object, rise-through-clouds, time-line fly-along,
X-ray scan, cross-section, macro match cut), procedural shark (rigged, swim drivers), Wattieza tree-fern, barren
globe, cartilage skeleton, fossil strata, dermal denticles. Captions per 15.4, 3-second hook text per 15.14.
Sets sit 5 km apart; camera clip_end keeps every shot to its own set.
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "kit"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import povkit as K  # noqa: E402
import timeline as tl  # noqa: E402

rad, F = math.radians, K.F
RNG = random.Random(11)
OCEAN, GLOBE, TL, STUDIO, FOSSIL, SKIN = (Vector((i * 5000.0, 0, 0)) for i in range(6))
G_S = {}


def S(n):
    return G_S[n]


# ---------------------------------------------------------------- materials
def nmat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")


def skin_mat(name, top=(0.2, 0.27, 0.33), belly=(0.86, 0.87, 0.85), L=3.0, xray=False):
    """Countershaded wet shark skin; optional X-ray scan + dissolve controlled by Value nodes SCAN / DISS."""
    m, nt, out = nmat(name)
    N, Lk = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    Lk.new(tc.outputs["Object"], sep.inputs[0])
    noise = N.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 3.0
    Lk.new(tc.outputs["Object"], noise.inputs["Vector"])
    zf = N.new("ShaderNodeMath")
    zf.operation = "MULTIPLY_ADD"
    zf.inputs[1].default_value = 1.0
    Lk.new(sep.outputs["Z"], zf.inputs[0])
    nsh = N.new("ShaderNodeMath")
    nsh.operation = "MULTIPLY"
    nsh.inputs[1].default_value = 0.06 * L
    Lk.new(noise.outputs["Fac"], nsh.inputs[0])
    Lk.new(nsh.outputs[0], zf.inputs[2])
    mr = N.new("ShaderNodeMapRange")
    mr.inputs["From Min"].default_value = 0.0
    mr.inputs["From Max"].default_value = 0.06 * L
    Lk.new(zf.outputs[0], mr.inputs["Value"])
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*belly, 1)
    mix.inputs[7].default_value = (*top, 1)
    Lk.new(mr.outputs[0], mix.inputs["Factor"])
    bs = N.new("ShaderNodeBsdfPrincipled")
    Lk.new(mix.outputs[2], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.36
    bs.inputs["Coat Weight"].default_value = 0.35
    bs.inputs["Coat Roughness"].default_value = 0.08
    bump = N.new("ShaderNodeBump")
    bn = N.new("ShaderNodeTexNoise")
    bn.inputs["Scale"].default_value = 260.0
    Lk.new(tc.outputs["Object"], bn.inputs["Vector"])
    Lk.new(bn.outputs["Fac"], bump.inputs["Height"])
    bump.inputs["Strength"].default_value = 0.12
    Lk.new(bump.outputs["Normal"], bs.inputs["Normal"])
    shader = bs.outputs[0]
    if xray:
        scan = N.new("ShaderNodeValue")
        scan.name = "SCAN"
        scan.outputs[0].default_value = 2.0 * L
        cmp = N.new("ShaderNodeMath")
        cmp.operation = "GREATER_THAN"
        Lk.new(sep.outputs["X"], cmp.inputs[0])
        Lk.new(scan.outputs[0], cmp.inputs[1])
        lw = N.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.35
        em = N.new("ShaderNodeEmission")
        em.inputs["Color"].default_value = (0.25, 0.85, 1.0, 1)
        em.inputs["Strength"].default_value = 2.2
        tr = N.new("ShaderNodeBsdfTransparent")
        gh = N.new("ShaderNodeMixShader")
        Lk.new(lw.outputs["Facing"], gh.inputs[0])
        Lk.new(tr.outputs[0], gh.inputs[1])
        Lk.new(em.outputs[0], gh.inputs[2])
        xm = N.new("ShaderNodeMixShader")
        Lk.new(cmp.outputs[0], xm.inputs[0])
        Lk.new(shader, xm.inputs[1])
        Lk.new(gh.outputs[0], xm.inputs[2])
        shader = xm.outputs[0]
        # dissolve tail -> nose (x from -0.75L .. +0.5L), noisy edge
        diss = N.new("ShaderNodeValue")
        diss.name = "DISS"
        diss.outputs[0].default_value = 0.0
        xn = N.new("ShaderNodeMapRange")
        xn.inputs["From Min"].default_value = -0.75 * L
        xn.inputs["From Max"].default_value = 0.5 * L
        Lk.new(sep.outputs["X"], xn.inputs["Value"])
        dn = N.new("ShaderNodeTexNoise")
        dn.inputs["Scale"].default_value = 9.0
        Lk.new(tc.outputs["Object"], dn.inputs["Vector"])
        add = N.new("ShaderNodeMath")
        add.operation = "MULTIPLY_ADD"
        add.inputs[1].default_value = 0.25
        Lk.new(dn.outputs["Fac"], add.inputs[0])
        Lk.new(xn.outputs[0], add.inputs[2])
        thr = N.new("ShaderNodeMath")
        thr.operation = "MULTIPLY_ADD"
        thr.inputs[1].default_value = 1.4
        thr.inputs[2].default_value = -0.1
        Lk.new(diss.outputs[0], thr.inputs[0])
        gone = N.new("ShaderNodeMath")
        gone.operation = "LESS_THAN"
        Lk.new(add.outputs[0], gone.inputs[0])
        Lk.new(thr.outputs[0], gone.inputs[1])
        tr2 = N.new("ShaderNodeBsdfTransparent")
        dm = N.new("ShaderNodeMixShader")
        Lk.new(gone.outputs[0], dm.inputs[0])
        Lk.new(shader, dm.inputs[1])
        Lk.new(tr2.outputs[0], dm.inputs[2])
        shader = dm.outputs[0]
    Lk.new(shader, out.inputs["Surface"])
    return m


def key_value(m, node, keys):
    s = m.node_tree.nodes[node].outputs[0]
    for f, v in keys:
        s.default_value = v
        s.keyframe_insert("default_value", frame=max(1, f))


def sky_world(sc):
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    nt = w.node_tree
    N, Lk = nt.nodes, nt.links
    bg = next(n for n in N if n.type == "BACKGROUND")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    Lk.new(tc.outputs["Generated"], sep.inputs[0])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[0].color = 0.02, (0.35, 0.8, 1.0, 1)
    ramp.color_ramp.elements[1].position, ramp.color_ramp.elements[1].color = 0.55, (0.02, 0.32, 0.95, 1)
    Lk.new(sep.outputs["Z"], ramp.inputs["Fac"])
    Lk.new(ramp.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.25
    sc.world = w


def sun(sc):
    s = K.link(bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")))
    s.data.energy, s.data.angle, s.data.color = 2.8, rad(2.5), (1.0, 0.94, 0.84)
    s.rotation_euler = (rad(48), rad(8), rad(30))


# ---------------------------------------------------------------- procedural shark (rigged, swim drivers)
SECT = [(0.00, 0.006, 0.006, 0.0), (0.03, 0.036, 0.03, 0.004), (0.08, 0.075, 0.064, 0.006), (0.18, 0.112, 0.094, 0.004),
        (0.30, 0.13, 0.11, 0.0), (0.45, 0.118, 0.098, -0.004), (0.60, 0.088, 0.074, -0.004), (0.75, 0.054, 0.044, 0.0),
        (0.86, 0.031, 0.024, 0.004), (0.90, 0.028, 0.02, 0.006)]


def add_fin(bm, pts, thick, M, mi=0):
    front = [bm.verts.new(M @ Vector((a, -thick / 2, b))) for a, b in pts]
    back = [bm.verts.new(M @ Vector((a, thick / 2, b))) for a, b in pts]
    f1 = bm.faces.new(front)
    f1.material_index = mi
    f2 = bm.faces.new(list(reversed(back)))
    f2.material_index = mi
    n = len(pts)
    for i in range(n):
        bm.faces.new([front[i], front[(i + 1) % n], back[(i + 1) % n], back[i]]).material_index = mi


def make_shark(name, L, skin, swim_w=0.2):
    bm = bmesh.new()
    NR = 20
    rings = []
    for u, h, w, zc in SECT:
        x = (0.5 - u) * L
        ring = []
        for k in range(NR):
            t = 2 * math.pi * k / NR
            zz = h * L * math.sin(t) * (0.82 if math.sin(t) < 0 else 1.0)
            ring.append(bm.verts.new((x, w * L * math.cos(t), zc * L + zz)))
        rings.append(ring)
    tip = bm.verts.new((0.5 * L + 0.012 * L, 0, 0.004 * L))
    for k in range(NR):
        bm.faces.new([tip, rings[0][(k + 1) % NR], rings[0][k]])
    for a, b in zip(rings, rings[1:]):
        for k in range(NR):
            bm.faces.new([a[k], a[(k + 1) % NR], b[(k + 1) % NR], b[k]])
    bm.faces.new(list(reversed(rings[-1])))
    xr = lambda u: (0.5 - u) * L  # noqa: E731
    th = 0.012 * L
    # caudal fin (heterocercal), dorsal, second dorsal, anal, pectorals, pelvics
    add_fin(bm, [(xr(0.86), -0.02 * L), (xr(0.86), 0.03 * L), (xr(1.05), 0.29 * L), (xr(1.08), 0.27 * L), (xr(0.96), 0.03 * L),
                 (xr(1.04), -0.17 * L), (xr(1.0), -0.17 * L)], th, Matrix.Identity(4))
    add_fin(bm, [(xr(0.27), 0.11 * L), (xr(0.40), 0.27 * L), (xr(0.43), 0.26 * L), (xr(0.42), 0.17 * L), (xr(0.46), 0.1 * L)],
            th, Matrix.Identity(4))
    add_fin(bm, [(xr(0.72), 0.045 * L), (xr(0.77), 0.09 * L), (xr(0.79), 0.085 * L), (xr(0.80), 0.04 * L)], th * 0.7,
            Matrix.Identity(4))
    add_fin(bm, [(xr(0.74), -0.04 * L), (xr(0.79), -0.075 * L), (xr(0.81), -0.07 * L), (xr(0.81), -0.03 * L)], th * 0.7,
            Matrix.Identity(4))
    for sgn in (1, -1):
        Mp = Matrix.Translation((0, sgn * 0.085 * L, -0.06 * L)) @ Matrix.Rotation(sgn * rad(-62), 4, "X")
        add_fin(bm, [(xr(0.2), 0.0), (xr(0.27), 0.2 * L), (xr(0.31), 0.19 * L), (xr(0.29), 0.0)], th * 0.8, Mp)
        Mv = Matrix.Translation((0, sgn * 0.04 * L, -0.07 * L)) @ Matrix.Rotation(sgn * rad(-55), 4, "X")
        add_fin(bm, [(xr(0.58), 0.0), (xr(0.63), 0.07 * L), (xr(0.65), 0.065 * L), (xr(0.65), 0.0)], th * 0.6, Mv)
        # eyes and gill slits
        es = bmesh.ops.create_uvsphere(bm, u_segments=12, v_segments=8, radius=0.011 * L,
                                       matrix=Matrix.Translation((xr(0.075), sgn * 0.05 * L, 0.024 * L)))
        for f in {f for v in es["verts"] for f in v.link_faces}:
            f.material_index = 1
        for g in range(5):
            gx = xr(0.155 + g * 0.018)
            gs = bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((gx, sgn * 0.093 * L, 0.0))
                                       @ Matrix.Diagonal((0.004 * L, 0.008 * L, 0.07 * L, 1)))
            for f in {f for v in gs["verts"] for f in v.link_faces}:
                f.material_index = 2
    me = bpy.data.meshes.new(name)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = K.link(bpy.data.objects.new(name, me))
    me.materials.append(skin)
    me.materials.append(K.mat("sharkeye", (0.01, 0.01, 0.012), 0.05, coat=1.0))
    me.materials.append(K.mat("gill", (0.06, 0.07, 0.08), 0.6))
    sub = ob.modifiers.new("sub", "SUBSURF")
    sub.levels = sub.render_levels = 2
    # armature chain nose -> tail tip
    xs = [0.52 * L, 0.25 * L, 0.05 * L, -0.15 * L, -0.32 * L, -0.48 * L, -0.74 * L]
    ad = bpy.data.armatures.new(name + "_arm")
    rig = K.link(bpy.data.objects.new(name + "_rig", ad))
    bpy.context.view_layer.objects.active = rig
    bpy.ops.object.mode_set(mode="EDIT")
    prev = None
    for i in range(6):
        b = ad.edit_bones.new(f"b{i}")
        b.head, b.tail = (xs[i], 0, 0), (xs[i + 1], 0, 0)
        if prev:
            b.parent, b.use_connect = prev, True
        prev = b
    bpy.ops.object.mode_set(mode="OBJECT")
    for i in range(6):
        ob.vertex_groups.new(name=f"b{i}")
    for v in me.vertices:
        x = v.co.x
        p = 0.0
        for i in range(6):
            if xs[i + 1] <= x <= xs[i] or (i == 0 and x > xs[0]) or (i == 5 and x < xs[6]):
                p = i + max(0.0, min(1.0, (xs[i] - x) / (xs[i] - xs[i + 1])))
                break
        b = min(5, int(p))
        f = p - b
        ob.vertex_groups[f"b{b}"].add([v.index], 1.0 - f * 0.5, "REPLACE")
        if b < 5:
            ob.vertex_groups[f"b{b + 1}"].add([v.index], f * 0.5, "REPLACE")
    ob.parent = rig
    am = ob.modifiers.new("arm", "ARMATURE")
    am.object = rig
    ob.modifiers.move(1, 0)
    rig["swim"] = 1.0
    amps = [0.02, 0.035, 0.06, 0.09, 0.13, 0.2]
    for i, pb in enumerate(rig.pose.bones):
        pb.rotation_mode = "XYZ"
        d = pb.driver_add("rotation_euler", 2).driver  # local Z = up for horizontal bones: lateral S-bend
        d.type = "SCRIPTED"
        v = d.variables.new()
        v.name, v.targets[0].id_type, v.targets[0].id = "s", "OBJECT", rig
        v.targets[0].data_path = '["swim"]'
        d.expression = f"s*{amps[i]:.3f}*sin(frame*{swim_w:.3f}-{i * 0.9:.2f})"
    return rig, ob


def swim_keys(rig, keys):
    for f, v in keys:
        rig["swim"] = v
        rig.keyframe_insert('["swim"]', frame=max(1, f))


def move(o, keys, interp="BEZIER"):
    """keys: [(t, loc, rot_deg)] in seconds."""
    for t, loc, rot in keys:
        o.location = loc
        o.rotation_euler = [rad(a) for a in rot]
        o.keyframe_insert("location", frame=F(t))
        o.keyframe_insert("rotation_euler", frame=F(t))
    for fc in K.fcurves(o):
        for k in fc.keyframe_points:
            k.interpolation = interp


# ---------------------------------------------------------------- set pieces
def ocean_set(M):
    base = OCEAN
    pl = K.prim("B", (1, 1, 1), base, m=M["water"], name="ocean")
    pl.scale = (1, 1, 1)
    oc = pl.modifiers.new("ocean", "OCEAN")
    oc.size, oc.spatial_size, oc.resolution, oc.wave_scale, oc.choppiness = 1.0, 60, 10, 0.36, 0.9
    oc.repeat_x = oc.repeat_y = 4
    oc.use_normals = True
    for f, tm in ((1, 0.0), (F(45), 22.0)):
        oc.time = tm
        oc.keyframe_insert("time", frame=f)
    for fc in K.fcurves(pl):
        for k in fc.keyframe_points:
            k.interpolation = "LINEAR"
    far = K.prim("B", (1500, 1500, 0.01), base + Vector((0, 0, -0.08)), m=M["water"], name="ocean_far")
    # barren rocky coast and the lone tree island
    for i in range(9):
        r = K.prim("S", (RNG.uniform(14, 30), RNG.uniform(10, 22), RNG.uniform(4, 11)),
                   base + Vector((RNG.uniform(-120, 120), RNG.uniform(140, 220), -2)), m=M["rock"], name="coast", verts=24)
        d = r.modifiers.new("dis", "DISPLACE")
        tx = bpy.data.textures.new("rockn", "CLOUDS")
        tx.noise_scale = 0.4
        d.texture, d.strength = tx, 2.5
    isl = K.prim("S", (7, 6, 2.2), base + Vector((0, 34, -0.8)), m=M["rock"], name="island", verts=32)
    tree = lone_tree(M, base + Vector((0, 34, 1.0)))
    return {"tree": tree, "island": isl, "far": far}


def lone_tree(M, at):
    root = K.empty("lonetree", at)
    K.prim("C", (0.35, 0.35, 3.2), (0, 0, 3.2), m=M["bark"], parent=root, name="trunk", verts=16)
    for i in range(7):
        a = 2 * math.pi * i / 7
        r = RNG.uniform(2.0, 3.0)
        c = K.prim("S", (r, r, r * 0.8), (math.cos(a) * 1.6, math.sin(a) * 1.6, 6.6 + RNG.uniform(-0.6, 0.8)), m=M["leaf"],
                   parent=root, name="canopy", verts=16)
        d = c.modifiers.new("dis", "DISPLACE")
        tx = bpy.data.textures.new("leafn", "CLOUDS")
        tx.noise_scale = 0.6
        d.texture, d.strength = tx, 0.8
    K.prim("S", (2.6, 2.6, 2.2), (0, 0, 8.3), m=M["leaf"], parent=root, name="canopy_top", verts=16)
    return root


def globe_set(M):
    base = GLOBE
    e = K.prim("S", (50, 50, 50), base, m=M["earth"], name="earth", verts=96)
    atm = K.prim("S", (51.5, 51.5, 51.5), base, m=M["atmo"], name="atmo", verts=64)
    for a in ("visible_shadow",):
        setattr(atm, a, False)
    return e


def earth_mat():
    """Procedural planet: oceans + continents; FOREST value 1 = green forests, 0 = barren (keyframed)."""
    m, nt, out = nmat("earth")
    N, Lk = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 2.2
    nz.inputs["Detail"].default_value = 6.0
    Lk.new(tc.outputs["Generated"], nz.inputs["Vector"])
    land = N.new("ShaderNodeMath")
    land.operation = "GREATER_THAN"
    land.inputs[1].default_value = 0.53
    Lk.new(nz.outputs["Fac"], land.inputs[0])
    fv = N.new("ShaderNodeValue")
    fv.name = "FOREST"
    fv.outputs[0].default_value = 1.0
    lc = N.new("ShaderNodeMix")
    lc.data_type = "RGBA"
    lc.inputs[6].default_value = (0.55, 0.38, 0.22, 1)   # barren
    lc.inputs[7].default_value = (0.08, 0.32, 0.08, 1)   # forest
    Lk.new(fv.outputs[0], lc.inputs["Factor"])
    sea = N.new("ShaderNodeMix")
    sea.data_type = "RGBA"
    sea.inputs[6].default_value = (0.02, 0.16, 0.42, 1)
    Lk.new(land.outputs[0], sea.inputs["Factor"])
    Lk.new(lc.outputs[2], sea.inputs[7])
    bs = N.new("ShaderNodeBsdfPrincipled")
    Lk.new(sea.outputs[2], bs.inputs["Base Color"])
    rr = N.new("ShaderNodeMath")
    rr.operation = "MULTIPLY_ADD"
    rr.inputs[1].default_value = 0.6
    rr.inputs[2].default_value = 0.25
    Lk.new(land.outputs[0], rr.inputs[0])
    Lk.new(rr.outputs[0], bs.inputs["Roughness"])
    Lk.new(bs.outputs[0], out.inputs["Surface"])
    return m


def tl_x(ma):
    return TL.x + 30.0 - ma / 450.0 * 90.0


def timeline_set(M):
    base = TL
    K.prim("B", (120, 40, 0.5), base + Vector((-15, 0, -0.5)), m=M["desert"], name="tl_ground")
    for i in range(14):
        K.prim("S", (RNG.uniform(1, 4), RNG.uniform(1, 3), RNG.uniform(0.4, 1.4)),
               base + Vector((RNG.uniform(-70, 35), RNG.choice([-1, 1]) * RNG.uniform(6, 30), 0)), m=M["rock"], name="tl_rock",
               verts=16)
    for i in range(40):
        K.prim("S", (RNG.uniform(0.3, 1.1), RNG.uniform(0.3, 0.9), RNG.uniform(0.15, 0.6)),
               base + Vector((RNG.uniform(-75, 35), RNG.uniform(-11, -3.5), 0)), m=M["rock"], name="tl_rock_near", verts=12)
    line = K.prim("C", (0.06, 0.06, 47), (base.x - 15, 0, 1.2), (0, rad(90), 0), m=M["neonC"], name="tl_line", verts=12)
    for ma in range(0, 451, 25):
        K.prim("C", (0.03, 0.03, 0.35), (tl_x(ma), 0, 1.2), m=M["neonC"], name="tick", verts=8)
    marks = {}
    for ma, label, col in ((450, "450 MILLION\nYEARS AGO", "neonY"), (385, "385 MILLION\nYEARS AGO", "neonG")):
        root = K.empty(f"mark{ma}", (tl_x(ma), 0, 1.2))
        K.prim("C", (0.12, 0.12, 1.1), (0, 0, 1.1), m=M[col], parent=root, name="pin", verts=16)
        K.prim("S", (0.3, 0.3, 0.3), (0, 0, 2.3), m=M[col], parent=root, name="pinball")
        t = K.text3d(label, 0.75, M[col], (0, 0, 3.6), (rad(90), 0, 0), parent=root)
        marks[ma] = root
    # 65 My bracket between the markers
    br = K.empty("bracket", (0, 0, 0))
    a, b = tl_x(450), tl_x(385)
    K.prim("C", (0.05, 0.05, (b - a) / 2), ((a + b) / 2, 0, 0.55), (0, rad(90), 0), m=M["neonY"], parent=br, name="brk",
           verts=8)
    for x in (a, b):
        K.prim("C", (0.05, 0.05, 0.35), (x, 0, 0.85), m=M["neonY"], parent=br, name="brk_end", verts=8)
    K.text3d("65 MILLION YEARS", 0.9, M["neonY"], ((a + b) / 2, 0, -0.35), (rad(90), 0, 0), parent=br)
    return line, marks, br


def wattieza(M, at, t0, t1):
    """Wattieza tree-fern: tall trunk + crown of frond branches; grows t0->t1, roots spread first."""
    root = K.empty("wattieza", at)
    grow = K.empty("w_grow", (0, 0, 0), parent=root)
    K.prim("C", (0.28, 0.28, 3.5), (0, 0, 3.5), m=M["bark"], parent=grow, name="w_trunk", verts=14)
    for i in range(10):
        a = 2 * math.pi * i / 10 + RNG.uniform(-0.2, 0.2)
        arm = K.empty("frond", (0, 0, 7.0), parent=grow, rot=(0, rad(-35 - RNG.uniform(0, 25)), a))
        K.prim("C", (0.07, 0.07, 2.3), (0, 0, 2.3), m=M["bark"], parent=arm, name="w_stalk", verts=8)
        for j in range(14):
            z = 0.5 + j * 0.3
            for sgn in (-1, 1):
                K.prim("B", (0.1, 0.62 - j * 0.035, 0.015), (sgn * 0.32, 0, z), (0, 0, sgn * rad(72)), m=M["fern"],
                       parent=arm, name="w_leaf", smooth=False)
    roots = []
    for i in range(9):
        a = 2 * math.pi * i / 9
        rr = K.prim("C", (0.07, 0.07, 1.4), (math.cos(a) * 1.2, math.sin(a) * 1.2, 0.05), (rad(90), 0, a + rad(90)),
                    m=M["bark"], parent=root, name="w_root", verts=8)
        roots.append(rr)
    K.kscale(grow, [(1, (1, 1, 0.0)), (F(t0), (0.2, 0.2, 0.02)), (F(t0 + (t1 - t0) * 0.6), (1, 1, 1.05)), (F(t1), (1, 1, 1))])
    for i, rr in enumerate(roots):
        K.kscale(rr, [(1, 0.0), (F(t0 - 0.2 + i * 0.05), 0.0), (F(t0 + 0.6 + i * 0.05), 1.0)])
    return root


def skeleton(M, rig, L):
    """Cartilage skeleton (glowing), bone-parented to the swim chain."""
    parts = []
    xs = [0.52 * L, 0.25 * L, 0.05 * L, -0.15 * L, -0.32 * L, -0.48 * L, -0.74 * L]

    def bone_for(x):
        for i in range(6):
            if xs[i + 1] <= x <= xs[i]:
                return f"b{i}"
        return "b0" if x > xs[0] else "b5"

    K.upd()

    def attach(o, x):
        world = rig.matrix_world @ o.matrix_basis  # parts are authored in shark-local coordinates
        bn = rig.data.bones[bone_for(x)]
        o.parent, o.parent_type, o.parent_bone = rig, "BONE", bn.name
        o.matrix_parent_inverse = (rig.matrix_world @ bn.matrix_local @ Matrix.Translation((0, bn.length, 0))).inverted()
        o.matrix_basis = world
        parts.append(o)

    for i in range(26):
        x = 0.36 * L - i * (1.08 * L / 26)
        r = 0.026 * L * (1 - i / 34)
        v = K.prim("C", (r, r, 0.012 * L), (x, 0, 0.0), (0, rad(90), 0), m=M["cart"], name="vert", verts=12)
        attach(v, x)
    sk = K.prim("S", (0.13 * L, 0.07 * L, 0.045 * L), (0.4 * L, 0, 0.01 * L), m=M["cart"], name="skull", verts=20)
    attach(sk, 0.4 * L)
    for sgn in (1, -1):
        jw = K.prim("T", (0.06 * L, 0.006 * L), (0.42 * L, 0, -0.04 * L), (0, rad(90), 0), m=M["cart"], name="jaw")
        jw.scale = (1, 1.3, 0.7)
        attach(jw, 0.42 * L)
        for g in range(5):
            gx = (0.5 - 0.155 - g * 0.018) * L
            ga = K.prim("T", (0.07 * L, 0.004 * L), (gx, 0, -0.01 * L), (0, rad(90), 0), m=M["cart"], name="gill_arch")
            attach(ga, gx)
        pf = K.prim("B", (0.06 * L, 0.004 * L, 0.08 * L), (0.22 * L, sgn * 0.14 * L, -0.12 * L), (sgn * rad(-62), 0, 0),
                    m=M["cart"], name="pec_cart")
        attach(pf, 0.22 * L)
    return parts


def denticle_mesh():
    """One dermal denticle: flat base + 3-ridged crown curving back (the 'tiny tooth' scale)."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.5, radius2=0.08, depth=0.45,
                          matrix=Matrix.Translation((0, 0, 0.22)) @ Matrix.Diagonal((1.0, 0.75, 1.0, 1)))
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((-0.25, 0, 0.42)) @ Matrix.Rotation(rad(-35), 4, "Y")
                          @ Matrix.Diagonal((1.1, 0.7, 0.12, 1)))
    for sy in (-0.22, 0.0, 0.22):
        bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Translation((-0.32, sy, 0.5)) @ Matrix.Rotation(rad(-35), 4, "Y")
                              @ Matrix.Diagonal((0.9, 0.06, 0.08, 1)))
    me = bpy.data.meshes.new("denticle")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(None)
    for p in me.polygons:
        p.use_smooth = True
    return me


def scatter_denticles(me, m, root, n, area, size, jitter=0.25, z=0.0, curve=0.0):
    out = []
    side = int(math.sqrt(n))
    for i in range(side):
        for j in range(side):
            x = (i / (side - 1) - 0.5) * area[0] + RNG.uniform(-jitter, jitter) * area[0] / side
            y = (j / (side - 1) - 0.5) * area[1] + RNG.uniform(-jitter, jitter) * area[1] / side
            o = K.link(bpy.data.objects.new("dent", me))
            o.material_slots[0].link = "OBJECT"
            o.material_slots[0].material = m
            o.parent = root
            zz = z - curve * (y * y + x * x * 0.3)
            o.location = (x, y, zz)
            o.rotation_euler = (RNG.uniform(-0.15, 0.15), RNG.uniform(-0.1, 0.1), RNG.uniform(-0.25, 0.25))
            s = size * RNG.uniform(0.85, 1.15)
            o.scale = (s, s, s)
            out.append(o)
    return out


# ---------------------------------------------------------------- build
def build(profile, fps):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    K._MC.clear()
    K._PHM.clear()
    K.G.update({"shots": {}, "props": []})
    bpy.context.preferences.edit.keyframe_new_interpolation_type = "BEZIER"
    sc = bpy.context.scene
    proj = json.load(open(os.path.join(HERE, "project.json"), encoding="utf-8"))
    W = tl.load(HERE)
    D = float(proj["duration_s"])
    G_S.clear()
    G_S.update(tl.shot_times(proj, W))
    K.scene_setup(sc, fps, D)
    sc.view_settings.exposure = -0.35
    for lk in ("AgX - Punchy", "Punchy"):
        try:
            sc.view_settings.look = lk
            break
        except TypeError:
            pass
    sky_world(sc)
    sun(sc)
    K.G["font"] = K.font()
    sc.render.film_transparent = False

    M = {"water": K.mat("water", (0.01, 0.16, 0.22), 0.07, trans=0.55),
         "rock": K.mat("rock", (0.42, 0.36, 0.3), 0.85), "bark": K.mat("bark", (0.22, 0.15, 0.09), 0.8),
         "leaf": K.mat("leaf", (0.12, 0.42, 0.1), 0.6), "fern": K.mat("fern", (0.18, 0.5, 0.12), 0.55),
         "desert": K.mat("desert", (0.72, 0.58, 0.42), 0.9), "earth": earth_mat(),
         "atmo": K.fx("atmo", (0.45, 0.8, 1.0), 1.4, "ghost", 0.12),
         "neonC": K.emis("neonC", (0.2, 0.9, 1.0), 6.0), "neonY": K.emis("neonY", (1.0, 0.82, 0.1), 6.0),
         "neonG": K.emis("neonG", (0.25, 1.0, 0.35), 6.0), "neonR": K.emis("neonR", (1.0, 0.15, 0.1), 6.0),
         "cart": K.emis("cart", (0.55, 0.95, 1.0), 4.5), "bone": K.mat("bone", (0.86, 0.82, 0.72), 0.5),
         "studio": K.mat("studio", (0.03, 0.12, 0.26), 0.7), "steel": K.mat("steel", (0.8, 0.8, 0.82), 0.18, 1.0),
         "dentF": K.emis("dentF", (0.3, 1.0, 0.45), 1.6), "dentS": K.mat("dentS", (0.18, 0.23, 0.28), 0.25, coat=0.6),
         "strata": [K.mat(f"strata{i}", c, 0.9) for i, c in enumerate(((0.62, 0.52, 0.4), (0.5, 0.4, 0.3), (0.68, 0.6, 0.47),
                                                                         (0.45, 0.36, 0.28), (0.58, 0.47, 0.35)))]}

    # ---- OCEAN (hook + loop): fin slices toward the lens, lone tree island behind
    oc = ocean_set(M)
    L1 = 4.4
    rig1, sh1 = make_shark("shark_ocean", L1, skin_mat("skin1", L=L1), 0.24)
    move(rig1, [(0.0, OCEAN + Vector((1.0, 3.2, -0.38)), (0, 0, -90)), (1.95, OCEAN + Vector((1.0, -4.0, -0.38)), (0, 0, -93)),
                (38.0, OCEAN + Vector((1.0, 11, -0.45)), (0, 0, -90)), (40.4, OCEAN + Vector((1.0, -0.8, -0.45)), (0, 0, -92))],
         "LINEAR")
    for i in range(6):  # wake foam streaks behind the fin
        fm = K.prim("B", (0.9, 0.05, 0.01), (0.0, 0.0, 0.0), m=K.mat("foam", (0.95, 0.97, 1.0), 0.4), name="foam")
        fm.parent = rig1
        fm.location = (-0.3 * L1 - i * 0.5, (0.25 + i * 0.12) * (1 if i % 2 else -1), 0.58)
        fm.rotation_euler = (0, 0, rad(18 if i % 2 else -18))

    # ---- GLOBE: forests vanish (pull-out), barren planet with a shark circling it
    earth = globe_set(M)
    for f, z in ((1, 0.0), (F(45), 70.0)):
        earth.rotation_euler = (0, 0, rad(z))
        earth.keyframe_insert("rotation_euler", frame=f)
    key_value(M["earth"], "FOREST", [(1, 1.0), (F(S("rise")[0] + 1.0), 1.0), (F(S("rise")[1] - 0.2), 0.0)])
    L2 = 14.0
    rig2, sh2 = make_shark("shark_orbit", L2, skin_mat("skin2", L=L2), 0.18)
    piv = K.empty("orbit_pivot", GLOBE)
    rig2.parent = piv
    rig2.location, rig2.rotation_euler = (0, -60, 0), (0, 0, 0)
    t0o, t1o = S("orbit")
    for f, a in ((F(t0o) - 8, -75), (F(t1o) + 8, 55)):
        piv.rotation_euler = (rad(8), 0, rad(a))
        piv.keyframe_insert("rotation_euler", frame=f)

    # ---- TIMELINE: 450 -> 385 MYA, ancient shark at 450, Wattieza grows at 385, 65 My bracket
    line, marks, br = timeline_set(M)
    L3 = 4.0
    rig3, sh3 = make_shark("shark_ancient", L3, skin_mat("skin3", top=(0.3, 0.33, 0.3), L=L3), 0.26)
    t0p, t1p = S("past450")
    move(rig3, [(t0p, Vector((tl_x(450) + 7, -3.0, 2.4)), (0, 0, 170)), (t1p + 0.5, Vector((tl_x(450) - 3, -0.8, 2.8)), (0, 0, 190))],
         "LINEAR")
    tw0, tw1 = S("wattieza")[0], S("roots")[1]
    wattieza(M, Vector((tl_x(385), 3.0, 0.0)), tw0 + 0.2, S("roots")[0] + 1.6)
    wl = K.text3d("WATTIEZA", 0.5, M["neonG"], (tl_x(385), 1.2, 9.4), (rad(90), 0, 0))
    K.hide_during(marks[385], [S("roots")])
    K.hide_during(wl, [S("roots")])
    K.pop(br, S("span65")[0] + 0.1)

    # ---- STUDIO: X-ray scan, cartilage crumbles vs bone, body vanishes leaving glowing scales, push-in
    cyc = K.prim("C", (14, 14, 8), STUDIO + Vector((0, 4, 4)), m=M["studio"], name="cyc", verts=48)
    cyc.data.polygons.foreach_set("use_smooth", [True] * len(cyc.data.polygons))
    fl = K.prim("B", (30, 30, 0.1), STUDIO + Vector((0, 0, -0.1)), m=M["studio"], name="studio_floor")
    L4 = 3.0
    xmat = skin_mat("skin4", L=L4, xray=True)
    rig4, sh4 = make_shark("shark_studio", L4, xmat, 0.2)
    rig4.location = STUDIO + Vector((0, 0, 1.6))
    rig4.rotation_euler = (0, 0, rad(180))
    parts = skeleton(M, rig4, L4)
    tx0, tx1 = S("xray")
    scan = K.prim("T", (0.62, 0.018), (0, 0, 0), (0, rad(90), 0), m=K.emis("scanring", (0.3, 0.95, 1.0), 3.0), name="scanring")
    scan.parent = rig4
    for t, x in ((tx0 + 0.15, 0.62 * L4), (tx1 - 0.2, -0.8 * L4)):
        scan.location = (x, 0, 0)
        scan.keyframe_insert("location", frame=F(t))
        key_value(xmat, "SCAN", [(F(t), x)])
    key_value(xmat, "SCAN", [(1, 2.0 * L4), (F(tx0 + 0.15) - 1, 2.0 * L4)])
    K.show(scan, [(tx0, tx1)])
    for p in parts:
        K.show(p, [(tx0, S("cartilage")[1])])
    # cartilage crumbles (each piece falls and shrinks), a bony fish skeleton beside it stays
    tc0, tc1 = S("cartilage")
    for p in parts:
        d = RNG.uniform(0, 1.2)
        tt = tc0 + 1.3 + d
        p.keyframe_insert("scale", frame=F(tt))
        p.scale = (0.0, 0.0, 0.0)
        p.keyframe_insert("scale", frame=F(tt + 0.5))
    fish = K.empty("bonefish", STUDIO + Vector((2.6, 1.2, 1.0)))
    for i in range(14):
        K.prim("C", (0.03, 0.03, 0.05), (0.7 - i * 0.1, 0, 0), (0, rad(90), 0), m=M["bone"], parent=fish, name="fspine", verts=8)
        if 2 < i < 11:
            for sgn in (1, -1):
                K.prim("C", (0.012, 0.012, 0.2), (0.7 - i * 0.1, 0, sgn * 0.2), m=M["bone"], parent=fish, name="frib", verts=6)
    K.prim("S", (0.22, 0.06, 0.16), (0.85, 0, 0), m=M["bone"], parent=fish, name="fskull")
    tagc = K.text3d("CARTILAGE", 0.13, M["neonC"], STUDIO + Vector((0, -0.6, 2.75)), (rad(90), 0, 0))
    tagb = K.text3d("BONE", 0.13, K.emis("tagW", (1, 1, 1), 3.0), STUDIO + Vector((2.6, 0.6, 1.62)), (rad(90), 0, 0))
    for o in (tagc, tagb):
        K.pop(o, tc0 + 0.2, tc1)
    K.show(fish, [(tc0, tc1)])
    swim_keys(rig4, [(1, 1.0), (F(S("vanish")[0]) + 4, 1.0), (F(S("vanish")[0]) + 14, 0.25)])
    tv0, tv1 = S("vanish")
    key_value(xmat, "DISS", [(1, 0.0), (F(tv0 + 0.25), 0.0), (F(tv1 - 0.4), 1.0)])
    key_value(xmat, "SCAN", [(F(tv0) - 1, -0.8 * L4), (F(tv0), 2.0 * L4)])
    # glowing scales left behind: sampled on the shark body, float up and drift
    dme = denticle_mesh()
    fl_root = K.empty("floaters", rig4.location)
    vs = [v.co for v in sh4.data.vertices]
    for i in range(70):
        c = Vector(vs[RNG.randrange(len(vs))])
        c = Matrix.Rotation(rad(180), 4, "Z") @ c
        o = K.link(bpy.data.objects.new("floatdent", dme))
        o.material_slots[0].link = "OBJECT"
        o.material_slots[0].material = M["dentF"]
        o.parent = fl_root
        s = 0.035
        o.rotation_euler = (RNG.uniform(0, 6), RNG.uniform(0, 6), RNG.uniform(0, 6))
        o.location = c
        o.scale = (0.0, 0.0, 0.0)
        o.keyframe_insert("scale", frame=1)
        o.keyframe_insert("scale", frame=F(tv0 + 0.3 + RNG.uniform(0, 0.8)))
        o.scale = (s, s, s)
        o.keyframe_insert("scale", frame=F(tv0 + 0.6 + RNG.uniform(0, 0.8)))
        o.keyframe_insert("location", frame=F(tv0 + 0.5))
        o.location = c + Vector((RNG.uniform(-0.3, 0.3), RNG.uniform(-0.3, 0.3), RNG.uniform(0.2, 0.7)))
        o.rotation_euler = (o.rotation_euler[0] + 2.5, o.rotation_euler[1] + 1.5, o.rotation_euler[2])
        o.keyframe_insert("location", frame=F(S("push")[1]))
        o.keyframe_insert("rotation_euler", frame=F(S("push")[1]))
    dust = K.emis("dust", (0.6, 0.9, 1.0), 2.0)
    for i in range(160):
        K.prim("S", (0.008, 0.008, 0.008), STUDIO + Vector((RNG.uniform(-5, 5), RNG.uniform(-5, 4), RNG.uniform(0.1, 3.4))),
               m=dust, name="dust", verts=6)
    grid = K.emis("grid", (0.15, 0.55, 0.9), 1.2)
    for i in range(-12, 13):
        K.prim("B", (0.008, 9, 0.004), STUDIO + Vector((i * 0.75, 0, 0.005)), m=grid, name="gridx", smooth=False)
        K.prim("B", (9, 0.008, 0.004), STUDIO + Vector((0, i * 0.75, 0.005)), m=grid, name="gridy", smooth=False)
    K.light("AREA", STUDIO + Vector((-3, -4, 4)), 700, (0.85, 0.92, 1.0), size=3, target=STUDIO + Vector((0, 0, 1.6)), name="st_key")
    K.light("AREA", STUDIO + Vector((3, 5, 3)), 900, (0.3, 0.75, 1.0), size=2, target=STUDIO + Vector((0, 0, 1.6)), name="st_rim")

    # ---- FOSSIL: rock strata cross-section, bony fish fossil, no shark skeleton (red X), tiny glowing scales, tweezers
    fz = FOSSIL
    for i in range(5):
        K.box(fz.x - 6, fz.x + 6, fz.y - 1.5, fz.y + 1.5, fz.z - (i + 1) * 0.8, fz.z - i * 0.8, M["strata"][i], bevel=0.0,
              name=f"layer{i}")
    ff = K.empty("fossilfish", fz + Vector((-1.6, -1.52, -1.25)), rot=(rad(90), 0, 0))
    for i in range(14):
        K.prim("C", (0.03, 0.03, 0.05), (0.7 - i * 0.1, 0, 0), (0, rad(90), 0), m=M["bone"], parent=ff, name="fosspine", verts=8)
        if 2 < i < 11:
            for sgn in (1, -1):
                K.prim("C", (0.012, 0.012, 0.2), (0.7 - i * 0.1, sgn * 0.2, 0), (rad(90), 0, 0), m=M["bone"], parent=ff,
                       name="fosrib", verts=6)
    K.prim("S", (0.22, 0.16, 0.05), (0.85, 0, 0), m=M["bone"], parent=ff, name="fosskull")
    ff.scale = (1.8, 1.8, 1.8)
    xq = K.poly("noSkel", K.x_pts(0.9), 0.02, M["neonR"], loc=fz + Vector((1.5, -1.53, -1.2)), rot=(rad(90), 0, 0))
    K.pop(xq, S("fossil")[0] + 1.0, S("scales")[0])
    lab = K.text3d("SHARK SKELETON?", 0.18, M["neonR"], fz + Vector((1.5, -1.56, -0.62)), (rad(90), 0, 0))
    K.pop(lab, S("fossil")[0] + 0.6, S("scales")[0])
    proot = K.empty("fossil_scales", fz + Vector((1.5, -1.52, -2.05)), rot=(rad(90), 0, 0))
    fos = scatter_denticles(dme, M["dentF"], proot, 25, (0.5, 0.3), 0.02, 0.4)
    for o in fos:
        K.pop(o, S("scales")[0] + RNG.uniform(0.1, 0.6), s=o.scale[0])
    tw = K.empty("tweezers", fz + Vector((1.9, -2.2, -1.75)))
    for sgn in (1, -1):
        K.prim("B", (0.012, 0.006, 0.45), (sgn * 0.02, 0, 0.45), (0, sgn * rad(2.5), 0), m=M["steel"], parent=tw,
               name="tw_blade", bevel=0.002)
    ts0, ts1 = S("scales")
    move(tw, [(ts0 + 0.4, fz + Vector((2.1, -2.3, -1.4)), (-35, 0, 25)), (ts1 - 0.4, fz + Vector((1.55, -1.62, -1.95)), (-48, 0, 12)),
              (ts1 + 0.2, fz + Vector((1.62, -1.75, -1.85)), (-40, 0, 12))])
    K.show(tw, [(ts0, ts1 + 0.3)])
    K.light("AREA", fz + Vector((-6, -3, -1.0)), 900, (1.0, 0.9, 0.75), size=2, target=fz + Vector((0, -1.5, -1.5)), name="fo_key")

    # ---- SKIN: living shark skin macro (same denticle, same framing as the fossil scale) under water caustics
    skr = K.empty("skin_root", SKIN)
    K.prim("S", (1.6, 1.0, 0.4), SKIN + Vector((0, 0, -0.42)), m=K.mat("skinbase", (0.1, 0.14, 0.18), 0.4, coat=0.5),
           name="skin_body", verts=48)
    scatter_denticles(dme, M["dentS"], skr, 400, (0.9, 0.7), 0.028, 0.3, curve=0.12)
    K.light("SPOT", SKIN + Vector((0.4, -0.8, 1.2)), 160, (0.75, 0.95, 1.0), target=SKIN, spot=45, name="sk_key")
    K.light("AREA", SKIN + Vector((-0.6, 0.8, 0.8)), 120, (0.3, 0.7, 1.0), size=1.0, target=SKIN, name="sk_rim")

    # ---------------------------------------------------------------- cameras (one flowing move per sequence)
    o = OCEAN
    a, b = S("fin")
    fy = lambda t: 3.2 + (-4.0 - 3.2) * min(1.0, t / 1.95)  # noqa: E731  fin y along its path
    fk = []
    for u in (0.0, 0.25, 0.5, 0.75, 1.0):
        t = a + u * (b - a)
        fk.append((u, o + Vector((-0.7 + 0.2 * u, -3.4 + 0.8 * u, 0.3 + 0.08 * u)), o + Vector((1.0, fy(t) + 0.25, 0.45))))
    K.cam_shot("fin", a, b, fk, lens=(26, 22), fstop=2.8,
               focus=[(u, Vector(p2) + Vector((0, -0.25, -0.05))) for u, _, p2 in fk], noise=1.3)
    a, b = S("lonetree")
    K.cam_shot("lonetree", a, b, [(0.0, o + Vector((0.6, -0.2, 0.9)), o + Vector((0, 34, 5))),
                                  (1.0, o + Vector((0.0, 8, 3.2)), o + Vector((0, 34, 6.5)))], lens=(24, 32), fstop=4.0,
               focus=o + Vector((0, 34, 5)), whip_in=-70)
    a, b = S("rise")
    K.cam_shot("rise", a, b, [(0.0, o + Vector((0, 10, 6)), o + Vector((0, 34, 4))),
                              (0.36, o + Vector((0, 22, 90)), o + Vector((0, 34, 0))),
                              (0.40, GLOBE + Vector((0, -62, 22)), GLOBE),
                              (1.0, GLOBE + Vector((0, -135, 40)), GLOBE)], lens=(24, 32), fstop=11.0, noise=0.8)
    # the rise move jumps sets inside fast motion: keep it continuous by splitting rig keys around the set jump
    a, b = S("past450")
    K.cam_shot("past450", a, b, [(0.0, Vector((tl_x(80), -7, 2.4)), Vector((tl_x(200), 0, 2.0))),
                                 (0.7, Vector((tl_x(420), -6, 2.6)), Vector((tl_x(450), 0, 3.0))),
                                 (1.0, Vector((tl_x(440), -5.2, 2.8)), Vector((tl_x(450), 0, 3.2)))], lens=(24, 30), fstop=3.5,
               focus=[(0.0, Vector((tl_x(200), 0, 2))), (0.7, Vector((tl_x(450), 0, 3)))], whip_in=60)
    a, b = S("wattieza")
    wx = tl_x(385)
    K.cam_shot("wattieza", a, b, [(0.0, Vector((tl_x(440), -6, 2.5)), Vector((tl_x(420), 0, 2.5))),
                                  (0.6, Vector((wx - 2, -8, 1.2)), Vector((wx, 3, 2.5))),
                                  (1.0, Vector((wx - 1, -7, 2.5)), Vector((wx, 3, 5.0)))], lens=(24, 28), fstop=4.0,
               focus=Vector((wx, 3, 3)))
    a, b = S("roots")
    K.cam_shot("roots", a, b, [(0.0, Vector((wx + 1.5, 0.6, 0.35)), Vector((wx, 3, 0.2))),
                               (0.5, Vector((wx + 1.2, 0.2, 3.0)), Vector((wx, 3, 6.0))),
                               (1.0, Vector((wx + 3.0, -3.0, 9.0)), Vector((wx, 3, 8.0)))], lens=(18, 22), fstop=2.8,
               focus=[(0.0, Vector((wx, 3, 0.2))), (0.5, Vector((wx, 3, 7)))], crash=(18, 22, 6))
    a, b = S("span65")
    K.cam_shot("span65", a, b, [(0.0, Vector(((tl_x(450) + tl_x(385)) / 2, -14, 6)), Vector(((tl_x(450) + tl_x(385)) / 2, 0, 0.5))),
                                (1.0, Vector(((tl_x(450) + tl_x(385)) / 2 + 1, -10, 3)), Vector(((tl_x(450) + tl_x(385)) / 2, 0, 0.3)))],
               lens=(24, 30), fstop=5.6, focus=Vector(((tl_x(450) + tl_x(385)) / 2, 0, 0.5)), whip_in=-70)
    a, b = S("orbit")
    K.cam_shot("orbit", a, b, [(0.0, GLOBE + Vector((60, -135, 34)), GLOBE + Vector((0, -20, 0))),
                               (1.0, GLOBE + Vector((-55, -138, 8)), GLOBE + Vector((0, -20, 0)))],
               lens=(35, 40), fstop=11, noise=0.6, whip_in=75)
    s4 = STUDIO + Vector((0, 0, 1.6))
    a, b = S("xray")
    K.cam_shot("xray", a, b, [(0.0, s4 + Vector((-2.8, -3.6, 0.6)), s4 + Vector((-0.4, 0, 0))),
                              (1.0, s4 + Vector((2.2, -2.6, -0.3)), s4 + Vector((0.8, 0, 0)))], lens=(26, 32), fstop=4.0,
               focus=s4, whip_in=80)
    a, b = S("cartilage")
    K.cam_shot("cartilage", a, b, [(0.0, s4 + Vector((0.6, -2.4, 0.3)), s4 + Vector((0.4, 0, 0))),
                                   (1.0, s4 + Vector((3.4, -2.6, 0.9)), s4 + Vector((1.8, 0.6, -0.5)))], lens=(35, 28),
               fstop=3.5, focus=[(0.0, s4), (0.6, s4 + Vector((2.6, 1.2, -0.6)))])
    f0 = FOSSIL + Vector((0, -1.5, -1.4))
    a, b = S("fossil")
    K.cam_shot("fossil", a, b, [(0.0, f0 + Vector((-2.5, -6, 2.5)), f0 + Vector((-1.6, 0, 0))),
                                (1.0, f0 + Vector((1.0, -3.0, 0.2)), f0 + Vector((1.5, 0, -0.1)))], lens=(28, 35), fstop=5.6,
               focus=[(0.0, f0 + Vector((-1.6, 0, 0))), (0.7, f0 + Vector((1.5, 0, 0)))], whip_in=-75)
    a, b = S("scales")
    sp = FOSSIL + Vector((1.5, -1.52, -2.05))
    K.cam_shot("scales", a, b, [(0.0, sp + Vector((-0.3, -1.6, 0.5)), sp), (1.0, sp + Vector((0.02, -0.26, 0.05)), sp)],
               lens=(50, 70), fstop=2.8, focus=sp + Vector((0, -0.01, 0)))
    a, b = S("skin")
    K.cam_shot("skin", a, b, [(0.0, SKIN + Vector((-0.05, -0.28, 0.12)), SKIN + Vector((0.05, 0, 0.0))),
                              (1.0, SKIN + Vector((0.35, -0.5, 0.3)), SKIN + Vector((0.3, 0, -0.02)))], lens=(90, 70), fstop=2.0,
               focus=[(0.0, SKIN + Vector((0.05, 0, 0.01))), (1.0, SKIN + Vector((0.3, 0, 0)))])
    a, b = S("vanish")
    K.cam_shot("vanish", a, b, [(0.0, s4 + Vector((-3.4, -3.0, 0.9)), s4), (1.0, s4 + Vector((0.8, -3.2, 1.6)), s4 + Vector((0.4, 0, 0.2)))],
               lens=(26, 30), fstop=4.0, focus=s4, whip_in=-70)
    a, b = S("push")
    K.cam_shot("push", a, b, [(0.0, s4 + Vector((-1.2, -3.2, 0.7)), s4 + Vector((0.2, 0, 0.4))),
                              (1.0, s4 + Vector((0.1, -1.1, 0.75)), s4 + Vector((0.2, 0, 0.55)))], lens=(30, 55), fstop=2.2,
               focus=[(0.0, s4 + Vector((0.2, 0, 0.4))), (1.0, s4 + Vector((0.2, -0.1, 0.55)))], whip_out=80)
    a, b = S("loop")
    K.cam_shot("loop", a, b, [(0.0, o + Vector((-0.5, -2.6, 0.38)), o + Vector((1.0, 9, 0.25))),
                              (1.0, o + Vector((-0.4, -2.4, 0.35)), o + Vector((1.0, 7, 0.25)))], lens=(24, 24), fstop=2.8,
               focus=o + Vector((1.0, 8, 0.2)), whip_in=-80)

    # ---- captions (15.4) + 3-second hook text (15.14), bloom compositor
    cap = K.captions_ref(sc, W, D, proj.get("hook_text", "SHARKS BEAT\nEVERY TREE"), ("EVERY", "TREE"), 3.0)
    K.compositor(sc, cap)
    print(f"BUILD_OK objects={len(bpy.data.objects)} frames={sc.frame_end} D={D} shots={len(K.G['shots'])}")
