"""CONTENT-20261130-0002 "The Painting Got It Wrong" - type B history explainer built to REFERENCE_12 / CLAUDE.md 15.

Three worlds, one flowing camera per sequence:
- PAINT: the legend as painted (sunrise, small rowboat, standing general, Stars and Stripes) built in 3D right behind
  a giant gilded frame in a Duesseldorf studio (1851), so the camera flies through the canvas.
- STUDIO: the painter's studio around that frame (the hook pull-out and the loop push-in).
- STORM: what really happened (Christmas night 1776, sleet and snow, ice, 60 ft Durham boats, 2,400 men in the dark).
The world shader switches sky per shot (Value node STORM) and splits storm/sunrise for the brush "swap" (SPLIT, TH).
All humans in the painting are MPFB (CC0) characters in wool coats, tricorns and cloaks; storm soldiers are cloaked
silhouettes (night). Captions 15.4, 3-second hook text 15.14.
"""
import json
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "kit"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import povkit as K  # noqa: E402
import timeline as tl  # noqa: E402

rad, F = math.radians, K.F
RNG = random.Random(1776)
TAG = "kit-chars-v2"
ST = Vector((5000.0, 0, 0))          # storm world
BOAT = Vector((0.0, 16.0, 0.0))      # painted rowboat (behind the studio's back wall, y = 4)
DUR = ST + Vector((0.0, -4.0, 0.0))  # hero Durham boat
G_S = {}


def S(n):
    return G_S[n]


def spans(*names):
    return [S(n) for n in names]


def nmat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()
    return m, nt, nt.nodes.new("ShaderNodeOutputMaterial")


def math_node(nt, op, a=None, b=None, va=0.0, vb=0.0):
    n = nt.nodes.new("ShaderNodeMath")
    n.operation = op
    n.inputs[0].default_value, n.inputs[1].default_value = va, vb
    if a is not None:
        nt.links.new(a, n.inputs[0])
    if b is not None:
        nt.links.new(b, n.inputs[1])
    return n.outputs[0]


def value_node(nt, name, v):
    n = nt.nodes.new("ShaderNodeValue")
    n.name = n.label = name
    n.outputs[0].default_value = v
    return n


def key_val(nt, name, keys, interp="LINEAR"):
    s = nt.nodes[name].outputs[0]
    for f, v in keys:
        s.default_value = v
        s.keyframe_insert("default_value", frame=max(1, f))
    ad = nt.animation_data
    if ad and ad.action:
        for fc in K.fcurves(nt):
            if name in fc.data_path:
                for k in fc.keyframe_points:
                    k.interpolation = interp


# ---------------------------------------------------------------- world: sunrise / storm / split
def world(sc):
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    nt = w.node_tree
    N, L = nt.nodes, nt.links
    bg = next(n for n in N if n.type == "BACKGROUND")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    sun_r = N.new("ShaderNodeValToRGB")  # sunrise: gold horizon -> rose -> deep blue
    cr = sun_r.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, (1.0, 0.55, 0.2, 1)
    cr.elements[1].position, cr.elements[1].color = 0.42, (0.05, 0.22, 0.62, 1)
    e = cr.elements.new(0.12)
    e.color = (0.95, 0.42, 0.32, 1)
    L.new(sep.outputs["Z"], sun_r.inputs["Fac"])
    sto = N.new("ShaderNodeValToRGB")  # storm night: slate horizon -> black-navy
    cs = sto.color_ramp
    cs.elements[0].position, cs.elements[0].color = 0.0, (0.05, 0.08, 0.13, 1)
    cs.elements[1].position, cs.elements[1].color = 0.4, (0.006, 0.01, 0.022, 1)
    L.new(sep.outputs["Z"], sto.inputs["Fac"])
    storm = value_node(nt, "STORM", 0.0)
    split = value_node(nt, "SPLIT", 0.0)
    th = value_node(nt, "TH", 1.0)
    gt = math_node(nt, "GREATER_THAN", sep.outputs["X"], th.outputs[0])
    sm = math_node(nt, "MULTIPLY", gt, split.outputs[0])
    mk = math_node(nt, "MAXIMUM", sm, storm.outputs[0])
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    L.new(mk, mix.inputs["Factor"])
    L.new(sun_r.outputs["Color"], mix.inputs[6])
    L.new(sto.outputs["Color"], mix.inputs[7])
    L.new(mix.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    sc.world = w
    return w


# ---------------------------------------------------------------- geometry helpers
def hull(name, Lh, W, H, m, at, rz=0.0, fullness=3.0, flat=1.0, n=26, k=11):
    """Lofted open boat hull along local X, gunwale at z = 0, keel at -H."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for i in range(n + 1):
        t = -1 + 2 * i / n
        w = max(0.02, W / 2 * (1 - abs(t) ** fullness))
        d = H * (1 - 0.55 * abs(t) ** 4)
        zg = H * 0.18 * t * t
        ring = []
        for j in range(k + 1):
            ph = -math.pi / 2 + math.pi * j / k
            y = w * math.sin(ph)
            z = zg - d * (abs(math.cos(ph)) ** flat)
            ring.append(bm.verts.new((t * Lh / 2, y, z)))
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for j in range(k):
            bm.faces.new((a[j], a[j + 1], b[j + 1], b[j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    o = K.link(bpy.data.objects.new(name, me))
    o.location, o.rotation_euler = at, (0, 0, rad(rz))
    me.materials.append(m)
    so = o.modifiers.new("sol", "SOLIDIFY")
    so.thickness = 0.05
    sb = o.modifiers.new("sub", "SUBSURF")
    sb.levels = sb.render_levels = 1
    for p in me.polygons:
        p.use_smooth = True
    return o


def tricorn(m, name="hat"):
    root = K.empty(name)
    pts = []
    for i in range(3):
        a0 = rad(90 + 120 * i)
        for j in range(7):
            a = a0 + rad(-40 + 80 * j / 6)
            r = 0.2 - 0.05 * abs(j - 3) / 3
            pts.append((r * math.cos(a), r * math.sin(a)))
    K.poly(name + "_brim", pts, 0.014, m, parent=root)
    rim = K.poly(name + "_rim", [(x * 0.93, y * 0.93) for x, y in pts], 0.05, m, parent=root)
    rim.scale = (1.0, 1.0, 1.0)
    K.prim("S", (0.1, 0.1, 0.075), (0, 0, 0.03), m=m, parent=root, name=name + "_crown", verts=16)
    return root


def soldier(m_cloak, m_hat, m_skin, crouch=False, musket=None, coll=None):
    """Night silhouette: cloak cone, head, tricorn, optional musket. Built at the origin, facing -Y."""
    h = 0.8 if crouch else 1.15
    bpy.ops.mesh.primitive_cone_add(vertices=14, radius1=0.36, radius2=0.14, depth=h, location=(0, 0, h / 2))
    body = bpy.context.object
    body.data.materials.append(m_cloak)
    body.name = "sold_body"
    head = K.prim("S", (0.1, 0.11, 0.12), (0, -0.02, h + 0.1), m=m_skin, name="sold_head", verts=12)
    hat = tricorn(m_hat, "sold_hat")
    hat.location = (0, -0.02, h + 0.2)
    parts = [body, head, hat] + list(hat.children)
    if musket:
        g = K.prim("C", (0.018, 0.018, 0.75), (0.22, -0.1, h * 0.55 + 0.3), (rad(-12), rad(8), 0), m=musket, name="musket", verts=6)
        parts.append(g)
    if coll:
        for o in parts:
            for c in list(o.users_collection):
                c.objects.unlink(o)
            coll.objects.link(o)
    return parts


def squad(M):
    """Collection of 10 cloaked soldiers for instancing on fleet boats (not linked to the scene)."""
    col = bpy.data.collections.new("SQUAD")
    for i in range(10):
        parts = soldier(M["cloakA" if i % 2 else "cloakB"], M["felt"], M["skin_dark"], crouch=i % 3 == 0, musket=M["iron"], coll=col)
        dx, dy = (i % 2 - 0.5) * 1.0, -6.5 + i * 1.35
        for o in parts:
            if o.parent is None:
                o.location += Vector((dx, dy, 0.0))
                o.rotation_euler.z += rad(RNG.uniform(-30, 30))
    return col


def tag(body, at, rz, M, size=0.14, w=None, parent=None):
    """Paper label tag (cream card, dark ink) with a string."""
    lines = body.split("\n")
    w = w or max(len(s) for s in lines) * size * 0.62 + size
    h = len(lines) * size * 1.25 + size * 0.6
    root = K.empty("tag", at, parent=parent, rot=(0, 0, rad(rz)))
    K.box(-w / 2, w / 2, -0.004, 0.004, -h / 2, h / 2, M["paper"], parent=root, bevel=0.003, name="tag_card")
    t = K.text3d(body, size, M["ink"], (0, -0.008, 0), (rad(90), 0, 0), parent=root, extrude=0.001)
    t.data.align_y = "CENTER"
    K.prim("C", (0.003, 0.003, 0.25), (0, 0, h / 2 + 0.25), m=M["ink"], parent=root, name="tag_string", verts=6)
    return root


def rewind_icon(m, at, rz, parent=None, s=0.35):
    root = K.empty("rewind", at, parent=parent, rot=(rad(90), 0, rad(rz)))
    for dx in (0.0, 0.55):
        K.poly("rw", [((-0.5 - dx) * s, 0), ((0.5 - dx) * s, 0.55 * s), ((0.5 - dx) * s, -0.55 * s)], 0.03, m, parent=root)
    return root


def dashed(m, a, b, n=14, w=0.12, z=0.08, arrow=True):
    a, b = Vector(a), Vector(b)
    d = (b - a)
    yaw = math.atan2(d.y, d.x)
    objs = []
    for i in range(n):
        p = a + d * ((i + 0.25) / n)
        objs.append(K.prim("B", (d.length / n * 0.3, w / 2, 0.02), (p.x, p.y, z), (0, 0, yaw), m=m, name="dash", smooth=False))
    if arrow:
        objs.append(K.poly("arrowhead", [(0.9, 0), (-0.3, 0.6), (-0.3, -0.6)], 0.04, m, loc=(b.x, b.y, z), rot=(0, 0, yaw)))
    return objs


def bob(o, amp=0.03, rot=1.5, sp=0.07, ph=0.0):
    z0 = o.location.z
    for i, path in ((2, "location"),):
        fc = o.driver_add(path, i)
        fc.driver.expression = f"{z0:.4f} + {amp} * sin(frame * {sp} + {ph:.2f})"
    fc = o.driver_add("rotation_euler", 0)
    fc.driver.expression = f"{rad(rot):.5f} * sin(frame * {sp * 0.8:.4f} + {ph + 1:.2f})"


def ice_floes(M, center, n, spread, near=None, avoid=None):
    out = []
    for i in range(n):
        sx, sy = RNG.uniform(0.6, 2.6), RNG.uniform(0.5, 2.0)
        p = center + Vector((RNG.uniform(-spread[0], spread[0]), RNG.uniform(near or -spread[1], spread[1]), 0.02))
        if avoid and (p - avoid[0]).length < avoid[1]:
            continue
        o = K.prim("S", (sx, sy, 0.14), p, (0, 0, RNG.uniform(0, 6.28)), m=M["ice"], name="floe", verts=8)
        d = o.modifiers.new("dis", "DISPLACE")
        tx = bpy.data.textures.get("floe_n") or bpy.data.textures.new("floe_n", "CLOUDS")
        tx.noise_scale = 0.5
        d.texture, d.strength = tx, 0.25
        bob(o, 0.025, 1.2, 0.05 + 0.03 * RNG.random(), RNG.uniform(0, 6))
        out.append(o)
    return out


def snow_gn(name, box_min, box_max, n, m, speed=1.6, wind=0.9, stretch=3.0, size=0.012):
    """Deterministic falling snow / sleet (Geometry Nodes + Scene Time): no particle cache across render chunks."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for _ in range(n):
        bm.verts.new((RNG.uniform(box_min[0], box_max[0]), RNG.uniform(box_min[1], box_max[1]), RNG.uniform(box_min[2], box_max[2])))
    bm.to_mesh(me)
    bm.free()
    o = K.link(bpy.data.objects.new(name, me))
    ng = bpy.data.node_groups.new(name + "_gn", "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    Nn, Ln = ng.nodes, ng.links
    gi, go = Nn.new("NodeGroupInput"), Nn.new("NodeGroupOutput")
    pos = Nn.new("GeometryNodeInputPosition")
    sep = Nn.new("ShaderNodeSeparateXYZ")
    Ln.new(pos.outputs[0], sep.inputs[0])
    tm = Nn.new("GeometryNodeInputSceneTime")

    def mth(op, a, b=None, vb=0.0):
        x = Nn.new("ShaderNodeMath")
        x.operation = op
        Ln.new(a, x.inputs[0])
        if b is not None:
            Ln.new(b, x.inputs[1])
        else:
            x.inputs[1].default_value = vb
        return x.outputs[0]
    H = box_max[2] - box_min[2]
    Wx = box_max[0] - box_min[0]
    fall = mth("MULTIPLY", tm.outputs["Seconds"], vb=speed)
    z = mth("SUBTRACT", mth("SUBTRACT", sep.outputs["Z"], vb=box_min[2]), fall)
    z = mth("ADD", mth("FLOORED_MODULO", z, vb=H), vb=box_min[2])
    drift = mth("MULTIPLY", tm.outputs["Seconds"], vb=wind)
    x = mth("ADD", mth("SUBTRACT", sep.outputs["X"], vb=box_min[0]), drift)
    x = mth("ADD", mth("FLOORED_MODULO", x, vb=Wx), vb=box_min[0])
    comb = Nn.new("ShaderNodeCombineXYZ")
    Ln.new(x, comb.inputs[0])
    Ln.new(sep.outputs["Y"], comb.inputs[1])
    Ln.new(z, comb.inputs[2])
    sp = Nn.new("GeometryNodeSetPosition")
    Ln.new(gi.outputs[0], sp.inputs["Geometry"])
    Ln.new(comb.outputs[0], sp.inputs["Position"])
    ico = Nn.new("GeometryNodeMeshIcoSphere")
    ico.inputs["Radius"].default_value = size
    ico.inputs["Subdivisions"].default_value = 1
    tr = Nn.new("GeometryNodeTransform")
    tr.inputs["Scale"].default_value = (1.0, 1.0, stretch)
    Ln.new(ico.outputs["Mesh"], tr.inputs["Geometry"])
    sm = Nn.new("GeometryNodeSetMaterial")
    sm.inputs["Material"].default_value = m
    Ln.new(tr.outputs[0], sm.inputs["Geometry"])
    inst = Nn.new("GeometryNodeInstanceOnPoints")
    Ln.new(sp.outputs[0], inst.inputs["Points"])
    Ln.new(sm.outputs[0], inst.inputs["Instance"])
    Ln.new(inst.outputs[0], go.inputs[0])
    mod = o.modifiers.new("snow", "NODES")
    mod.node_group = ng
    return o


# ---------------------------------------------------------------- MPFB people (painted boat)
def stand(a, lean=0.0):
    K.aim(a, "thigh_l", (0.1, -0.42, -1))
    K.aim(a, "calf_l", (0.05, 0.08, -1))
    K.aim(a, "foot_l", (0.05, -1, -0.2))
    K.aim(a, "thigh_r", (-0.1, 0.14, -1))
    K.aim(a, "calf_r", (-0.04, 0.2, -1))
    K.aim(a, "foot_r", (-0.05, -1, -0.25))
    for b, v in (("spine_01", -0.06), ("spine_02", -0.04), ("spine_03", 0.0)):
        K.aim(a, b, (0, v + lean, 1))


def general(a):
    stand(a)
    K.aim(a, "neck_01", (0, -0.1, 1))
    K.aim(a, "head", (0.06, -0.22, 1))
    K.aim(a, "upperarm_r", (-0.25, 0.05, -1))
    K.aim(a, "lowerarm_r", (-0.2, -0.5, -0.55))
    K.aim(a, "hand_r", (-0.1, -0.6, -0.5))
    K.aim(a, "upperarm_l", (0.28, -0.12, -1))
    K.aim(a, "lowerarm_l", (0.08, -0.75, -0.3))


def flag_bearer(a):
    stand(a, lean=0.12)
    K.aim(a, "head", (0.0, -0.05, 1))
    K.aim(a, "upperarm_l", (0.25, -0.38, 0.7))
    K.aim(a, "lowerarm_l", (0.04, -0.1, 1))
    K.aim(a, "upperarm_r", (-0.32, -0.42, 0.15))
    K.aim(a, "lowerarm_r", (-0.06, -0.3, 1))


def rower(a, ph):
    for s, x in ((1, "l"), (-1, "r")):
        K.aim(a, f"thigh_{x}", (0.15 * s, -1, 0.05))
        K.aim(a, f"calf_{x}", (0.08 * s, -0.25, -1))
        K.aim(a, f"foot_{x}", (0.05 * s, -1, -0.2))
    lean = (-0.35, -0.3, -0.25) if ph == 0 else (0.25, 0.2, 0.15)
    for b, v in zip(("spine_01", "spine_02", "spine_03"), lean):
        K.aim(a, b, (0, v, 1))
    K.aim(a, "head", (0, -0.3 if ph == 0 else -0.08, 1))
    for s, x in ((1, "l"), (-1, "r")):
        if ph == 0:
            K.aim(a, f"upperarm_{x}", (0.3 * s, -1, -0.35))
            K.aim(a, f"lowerarm_{x}", (0.1 * s, -1, -0.1))
        else:
            K.aim(a, f"upperarm_{x}", (0.35 * s, 0.4, -1))
            K.aim(a, f"lowerarm_{x}", (0.15 * s, -1, 0.25))


def snap(a):
    return {pb.name: pb.rotation_quaternion.copy() for pb in a.pose.bones}


def key_cycle(a, A, B, period, D, ph=0.0):
    t, i = -ph, 0
    while t < D + period:
        q = A if i % 2 == 0 else B
        f = max(1, F(max(0.0, t)))
        for pb in a.pose.bones:
            pb.rotation_quaternion = q[pb.name]
            pb.keyframe_insert("rotation_quaternion", frame=f)
        t += period / 2
        i += 1


def dress(ch, M, coat):
    for o in ch["meshes"]:
        low = o.name.lower()
        if any(k in low for k in ("suit", "shoe", "shirt", "pants", "jacket", "boot")):
            o.data.materials.clear()
            o.data.materials.append(M["shoe"] if "shoe" in low or "boot" in low else coat)


def place(ch, at, rz, posefn):
    a = ch["arm"]
    a.rotation_euler = (0, 0, rad(rz))
    K.pose_reset(a)
    posefn(a)
    K.upd()
    pel = K.bone_world(a, "pelvis")
    a.location += Vector(at) - pel
    K.upd()
    return a


def hat_on(a, M, cloak=False):
    hw = K.bone_world(a, "head")
    ht = K.bone_world(a, "head", tail=True)
    h = tricorn(M["felt"], "hat")
    h.location = ht + (ht - hw).normalized() * 0.02 + Vector((0, 0, 0.03))
    h.rotation_euler = (0, 0, a.rotation_euler.z + rad(90))
    K.bone_parent(h, a, "head")
    if cloak:
        sp = K.bone_world(a, "spine_03", tail=True)
        bpy.ops.mesh.primitive_cone_add(vertices=24, radius1=0.46, radius2=0.2, depth=1.25, location=sp - Vector((0, 0, 0.6)))
        c = bpy.context.object
        c.data.materials.append(M["cloak_gen"])
        c.name = "cloak"
        K.bone_parent(c, a, "spine_03")


# ---------------------------------------------------------------- the flag (Stars and Stripes, 13-star circle)
def flag_material():
    m, nt, out = nmat("flag")
    N, L = nt.nodes, nt.links
    uv = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(uv.outputs["UV"], sep.inputs[0])
    u, v = sep.outputs["X"], sep.outputs["Y"]
    stripe = math_node(nt, "FLOOR", math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", None, v, va=1.0), None, vb=13.0))
    odd = math_node(nt, "FLOORED_MODULO", stripe, None, vb=2.0)
    canton = math_node(nt, "MULTIPLY", math_node(nt, "LESS_THAN", u, None, vb=0.4),
                       math_node(nt, "GREATER_THAN", v, None, vb=6.0 / 13.0))
    cx = math_node(nt, "MULTIPLY", math_node(nt, "SUBTRACT", math_node(nt, "DIVIDE", u, None, vb=0.4), None, vb=0.5), None, vb=1.4)
    cy = math_node(nt, "SUBTRACT", math_node(nt, "DIVIDE", math_node(nt, "SUBTRACT", v, None, vb=6.0 / 13.0), None, vb=7.0 / 13.0), None, vb=0.5)
    r = math_node(nt, "SQRT", math_node(nt, "ADD", math_node(nt, "MULTIPLY", cx, cx), math_node(nt, "MULTIPLY", cy, cy)))
    ang = math_node(nt, "ARCTAN2", cy, cx)
    ring = math_node(nt, "LESS_THAN", math_node(nt, "ABSOLUTE", math_node(nt, "SUBTRACT", r, None, vb=0.32)), None, vb=0.075)
    dots = math_node(nt, "GREATER_THAN", math_node(nt, "COSINE", math_node(nt, "MULTIPLY", ang, None, vb=13.0)), None, vb=0.5)
    star = math_node(nt, "MULTIPLY", ring, dots)
    c1 = N.new("ShaderNodeMix")
    c1.data_type = "RGBA"
    L.new(odd, c1.inputs["Factor"])
    c1.inputs[6].default_value, c1.inputs[7].default_value = (0.62, 0.03, 0.05, 1), (0.92, 0.9, 0.84, 1)
    c2 = N.new("ShaderNodeMix")
    c2.data_type = "RGBA"
    L.new(star, c2.inputs["Factor"])
    c2.inputs[6].default_value, c2.inputs[7].default_value = (0.03, 0.06, 0.28, 1), (0.95, 0.93, 0.86, 1)
    c3 = N.new("ShaderNodeMix")
    c3.data_type = "RGBA"
    L.new(canton, c3.inputs["Factor"])
    L.new(c1.outputs[2], c3.inputs[6])
    L.new(c2.outputs[2], c3.inputs[7])
    bs = N.new("ShaderNodeBsdfPrincipled")
    L.new(c3.outputs[2], bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = 0.8
    bs.inputs["Sheen Weight"].default_value = 0.4
    L.new(bs.outputs[0], out.inputs[0])
    return m


def make_flag(m, pole_top):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=24, size=1.0)
    f = bpy.context.object
    f.name = "flag"
    f.scale = (1.9, 1.0, 1.0)
    bpy.ops.object.transform_apply(scale=True)
    for vtx in f.data.vertices:
        vtx.co.x -= 0.95  # pole edge at x = 0, fly toward -X
    vg = f.vertex_groups.new(name="fly")
    for vtx in f.data.vertices:
        vg.add([vtx.index], min(1.0, abs(vtx.co.x) / 1.9) ** 1.2, "REPLACE")
    f.rotation_euler = (rad(90), 0, 0)
    f.location = pole_top - Vector((0, 0, 0.5))
    wv = f.modifiers.new("wave", "WAVE")
    wv.use_x, wv.use_y = True, False
    wv.height, wv.width, wv.speed, wv.narrowness = 0.11, 0.55, 0.06, 1.2
    wv.vertex_group = "fly"
    wv2 = f.modifiers.new("wave2", "WAVE")
    wv2.use_x, wv2.use_y = False, True
    wv2.height, wv2.width, wv2.speed = 0.05, 0.4, 0.045
    wv2.vertex_group = "fly"
    sb = f.modifiers.new("sub", "SUBSURF")
    sb.levels = sb.render_levels = 1
    so = f.modifiers.new("sol", "SOLIDIFY")
    so.thickness = 0.006
    f.data.materials.append(m)
    for p in f.data.polygons:
        p.use_smooth = True
    return f


# ---------------------------------------------------------------- sets
def studio(M):
    """Duesseldorf studio, 1851: room x -6..6, y -5..4, z 0..6.6; the canvas is an opening in the back wall."""
    K.box(-6, 6, -5, 4.0, -0.1, 0, M["floor"], name="st_floor", bevel=0)
    K.box(-6, 6, -5, 4.0, 6.6, 6.8, M["plaster"], name="st_ceiling", bevel=0)
    K.box(-6.2, -6, -5, 4.2, 0, 6.6, M["plaster"], name="st_wall_l", bevel=0)
    K.box(6, 6.2, -5, 4.2, 0, 6.6, M["plaster"], name="st_wall_r", bevel=0)
    K.box(-6, 6, -5.2, -5, 0, 6.6, M["plaster"], name="st_wall_f", bevel=0)
    fx0, fx1, fz0, fz1 = -3.24, 3.24, 0.55, 4.35
    K.box(-6, fx0, 4.0, 4.25, 0, 6.6, M["plaster"], name="bw_l", bevel=0)
    K.box(fx1, 6, 4.0, 4.25, 0, 6.6, M["plaster"], name="bw_r", bevel=0)
    K.box(fx0, fx1, 4.0, 4.25, 0, fz0, M["plaster"], name="bw_b", bevel=0)
    K.box(fx0, fx1, 4.0, 4.25, fz1, 6.6, M["plaster"], name="bw_t", bevel=0)
    for (x0, x1, z0, z1) in ((fx0 - 0.28, fx1 + 0.28, fz0 - 0.28, fz0), (fx0 - 0.28, fx1 + 0.28, fz1, fz1 + 0.28),
                             (fx0 - 0.28, fx0, fz0, fz1), (fx1, fx1 + 0.28, fz0, fz1)):
        K.box(x0, x1, 3.86, 4.02, z0, z1, M["gold"], name="frame", bevel=0.03)
    for (x0, x1, z0, z1) in ((fx0 - 0.08, fx1 + 0.08, fz0 - 0.08, fz0 - 0.02), (fx0 - 0.08, fx1 + 0.08, fz1 + 0.02, fz1 + 0.08)):
        K.box(x0, x1, 3.8, 3.86, z0, z1, M["gold2"], name="frame_in", bevel=0.01)
    for x in (-4.6, 4.6):  # wooden scaffold / ladders beside the giant canvas
        for dx in (-0.25, 0.25):
            K.box(x + dx - 0.04, x + dx + 0.04, 3.2, 3.3, 0, 5.2, M["wood"], name="ladder", bevel=0.01)
        for z in range(1, 13):
            K.box(x - 0.25, x + 0.25, 3.22, 3.28, z * 0.4, z * 0.4 + 0.04, M["wood"], name="rung", bevel=0.005)
    K.box(-2.2, 2.2, 2.6, 3.3, 1.6, 1.68, M["wood"], name="plank", bevel=0.01)
    for x in (-2.0, 2.0):
        K.box(x - 0.05, x + 0.05, 2.9, 3.0, 0, 1.6, M["wood"], name="trestle", bevel=0.005)
    # painter's table, palette, brushes, paint pots, oil lamps, props (>= 30)
    K.box(-2.6, -0.8, -0.6, 0.4, 0.86, 0.92, M["wood_dark"], name="table", bevel=0.01)
    for x, y in ((-2.5, -0.5), (-0.9, -0.5), (-2.5, 0.3), (-0.9, 0.3)):
        K.box(x - 0.03, x + 0.03, y - 0.03, y + 0.03, 0, 0.86, M["wood_dark"], name="tleg", bevel=0.004)
    pal = K.prim("C", (0.32, 0.22, 0.008), (-1.7, -0.1, 0.94), (0, 0, rad(20)), m=M["wood"], name="palette", verts=32)
    for i, c in enumerate(("p_red", "p_gold", "p_blue", "p_white", "p_brown", "p_sky")):
        a = rad(30 + i * 42)
        K.prim("S", (0.035, 0.035, 0.015), (-1.7 + 0.22 * math.cos(a), -0.1 + 0.14 * math.sin(a), 0.955), m=M[c], name="blob", verts=10)
    for i in range(5):
        jar = K.prim("C", (0.06, 0.06, 0.09), (-2.35 + i * 0.13, 0.22, 1.01), m=M["glass"], name="jar", verts=16)
        for j in range(3):
            K.prim("C", (0.006, 0.006, 0.2), (-2.35 + i * 0.13 + (j - 1) * 0.02, 0.22, 1.18), (rad((j - 1) * 9), rad(RNG.uniform(-8, 8)), 0),
                   m=M["wood"], name="brush", verts=6)
        del jar
    for i in range(7):
        K.prim("C", (0.035, 0.035, 0.05), (-1.2 + (i % 4) * 0.09, -0.45 + (i // 4) * 0.1, 0.97), m=M[("p_red", "p_gold", "p_blue", "p_white")[i % 4]],
               name="pot", verts=12)
    for x, y, z in ((-2.4, -0.3, 0.92), (5.4, 2.8, 0.0), (-5.4, -3.6, 0.0)):
        K.prim("C", (0.08, 0.08, 0.12), (x, y, z + 0.12), m=M["brass"], name="lamp_base", verts=16)
        K.prim("S", (0.09, 0.09, 0.14), (x, y, z + 0.36), m=M["lamp_glow"], name="lamp_glass", verts=16)
        K.light("POINT", (x, y, z + 0.4), 60, (1.0, 0.62, 0.3), size=0.1, name="oil_lamp")
    K.box(-1.0, 1.4, -3.4, -2.2, 0, 0.45, M["wood_dark"], name="chest", bevel=0.02)
    K.box(2.2, 3.0, -1.2, -0.4, 0, 0.5, M["wood"], name="stool", bevel=0.02)
    K.prim("C", (0.22, 0.22, 0.45), (4.6, -2.6, 0.45), m=M["plaster_bust"], name="plinth", verts=24)
    K.prim("S", (0.17, 0.2, 0.24), (4.6, -2.6, 1.15), m=M["plaster_bust"], name="bust", verts=24)
    for i in range(6):
        K.prim("C", (0.12, 0.12, 0.9), (5.2 - i * 0.28, 3.4, 0.9), (rad(RNG.uniform(-10, 10)), 0, 0), m=M["canvas"], name="roll", verts=16)
    K.box(3.2, 4.8, -4.9, -4.85, 1.2, 2.4, M["canvas"], name="sketch1", bevel=0.005)
    K.box(-4.8, -3.0, -4.9, -4.85, 1.4, 2.6, M["canvas"], name="sketch2", bevel=0.005)
    K.box(-3.5, 3.5, -4.0, 1.5, 0.0, 0.012, M["rug"], name="rug", bevel=0)
    for i in range(8):
        K.box(-5.9, -5.7, -3.8 + i * 0.32, -3.55 + i * 0.32, 0.9, 1.15 + RNG.uniform(0, 0.12), M[("book1", "book2")[i % 2]], name="book", bevel=0.004)
    K.box(-5.95, -5.6, -4.0, -1.2, 0.85, 0.9, M["wood_dark"], name="shelf", bevel=0.005)
    K.box(-6.05, -5.95, -1.0, 1.4, 1.6, 4.4, M["window"], name="window", bevel=0)
    K.light("AREA", (-5.5, 0.2, 3.0), 900, (0.85, 0.9, 1.0), size=(2.6, 2.8), rot=(0, rad(-90), 0), name="win_light")
    K.prim("C", (0.03, 0.03, 0.9), (2.6, -0.8, 1.4), (rad(-25), 0, rad(30)), m=M["wood"], name="maulstick", verts=8)
    for i in range(4):
        K.prim("S", (0.12, 0.1, 0.03), (2.4 + i * 0.12, -0.7 + i * 0.07, 0.52), m=M["rag"], name="rag", verts=12)
    tg = tag("DÜSSELDORF\nGERMANY  1851", Vector((-3.05, 3.7, 3.6)), 0, M, size=0.16)
    tg2 = tag("1776  >  1851\n75 YEARS LATER", Vector((-1.0, 3.6, 2.9)), 0, M, size=0.15)
    rw = rewind_icon(M["cyan"], Vector((0.95, 3.6, 2.95)), 0)
    return {"tag1": tg, "tag2": tg2, "rewind": rw}


def paint_world(M):
    """The legend as painted: sunrise river, ice, far shore, small rowboat with 8 people and the flag."""
    wat = K.prim("B", (1, 1, 1), (0, 64.5, 0), m=M["water_sun"], name="river_sun")
    oc = wat.modifiers.new("ocean", "OCEAN")
    oc.size, oc.spatial_size, oc.resolution, oc.wave_scale, oc.choppiness = 1.0, 40, 9, 0.22, 0.8
    oc.repeat_x, oc.repeat_y = 6, 3  # y 4.5..124.5: never inside the studio (y < 4)
    for f, tm in ((1, 0.0), (F(40), 16.0)):
        oc.time = tm
        oc.keyframe_insert("time", frame=f)
    K.box(-300, 300, 4.3, 400, -0.6, -0.5, M["water_sun"], name="river_far", bevel=0)
    ice_floes(M, Vector((0, 40, 0)), 46, (28, 34), near=-30, avoid=(BOAT, 4.5))
    for i in range(7):  # snowy far shore + pines
        b = K.prim("S", (RNG.uniform(18, 30), 6, RNG.uniform(1.5, 3)), (-80 + i * 26, 72 + RNG.uniform(-3, 3), 0), m=M["snow"], name="shore", verts=20)
        del b
    for i in range(40):
        x, y = RNG.uniform(-90, 90), RNG.uniform(74, 84)
        h = RNG.uniform(4, 9)
        bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=h * 0.28, radius2=0, depth=h, location=(x, y, h / 2 + 1))
        bpy.context.object.data.materials.append(M["pine"])
    for i in range(9):  # sunrise clouds
        c = K.prim("S", (RNG.uniform(14, 30), RNG.uniform(4, 7), RNG.uniform(2, 4)), (RNG.uniform(-90, 90), RNG.uniform(120, 170), RNG.uniform(14, 40)),
                   m=M["cloud"], name="cloud", verts=16)
        del c
    hl = hull("rowboat", 7.6, 2.0, 0.8, M["hull"], BOAT + Vector((0, 0, 0.42)), fullness=2.6, flat=0.8)
    for x in (-2.9, -1.9, 0.5, 2.7):
        K.box(x - 0.12, x + 0.12, BOAT.y - 0.85, BOAT.y + 0.85, 0.22, 0.27, M["wood"], name="thwart", bevel=0.01)
    bob(hl, 0.03, 1.0, 0.06, 0.0)
    return {"hull": hl}


def storm_world(M):
    wat = K.prim("B", (1, 1, 1), ST + Vector((0, 0, 0)), m=M["water_night"], name="river_night")
    oc = wat.modifiers.new("ocean", "OCEAN")
    oc.size, oc.spatial_size, oc.resolution, oc.wave_scale, oc.choppiness = 1.0, 40, 9, 0.4, 1.0
    oc.repeat_x, oc.repeat_y = 5, 3
    for f, tm in ((1, 0.0), (F(40), 20.0)):
        oc.time = tm
        oc.keyframe_insert("time", frame=f)
    K.box(ST.x - 400, ST.x + 400, -300, 300, -0.6, -0.5, M["water_night"], name="river_night_far", bevel=0)
    ice_floes(M, ST, 120, (70, 34), avoid=(DUR, 10.5))
    for side, y in ((-1, -38), (1, 38)):
        for i in range(8):
            K.prim("S", (RNG.uniform(16, 26), 7, RNG.uniform(2, 3.5)), ST + Vector((-90 + i * 26, y + side * RNG.uniform(0, 4), 0)), m=M["snow_night"],
                   name="bank", verts=18)
        for i in range(30):
            h = RNG.uniform(5, 10)
            bpy.ops.mesh.primitive_cone_add(vertices=8, radius1=h * 0.27, radius2=0, depth=h,
                                            location=ST + Vector((RNG.uniform(-100, 100), y + side * RNG.uniform(5, 14), h / 2 + 1.5)))
            bpy.context.object.data.materials.append(M["pine_night"])
    # hero Durham boat: 60 ft (18.3 m), flat, poled
    dh = hull("durham", 18.3, 2.5, 0.75, M["hull_night"], DUR + Vector((0, 0, 0.42)), rz=90, fullness=7, flat=0.35)
    bob(dh, 0.035, 0.8, 0.05, 1.0)
    K.upd()  # parent inverses below need the evaluated matrix
    men = []
    for i in range(16):
        parts = soldier(M["cloakA" if i % 2 else "cloakB"], M["felt"], M["skin_dark"], crouch=i % 4 != 0, musket=M["iron"])
        root = [p for p in parts if p.parent is None]
        y = -7.6 + i * 0.98
        x = (i % 2 - 0.5) * 1.05
        for p in root:
            p.location += DUR + Vector((x, y, 0.05))
            p.rotation_euler.z += rad(180 + RNG.uniform(-25, 25))
            p.parent = dh
            p.matrix_parent_inverse = dh.matrix_world.inverted()
        men += root
    poles = []
    for i, y in enumerate((-6.5, -1.5, 3.5)):  # standing men poling against the current
        parts = soldier(M["cloakA"], M["felt"], M["skin_dark"], crouch=False)
        for p in [p for p in parts if p.parent is None]:
            p.location += DUR + Vector((1.15 * (1 if i % 2 else -1), y, 0.05))
            p.parent = dh
            p.matrix_parent_inverse = dh.matrix_world.inverted()
        pole = K.prim("C", (0.03, 0.03, 2.6), DUR + Vector((1.5 * (1 if i % 2 else -1), y - 1.0, -0.4)), (rad(-28), rad(10 * (1 if i % 2 else -1)), 0),
                      m=M["wood"], name="setting_pole", verts=8)
        for k in range(0, 40):
            t = k * 0.8
            pole.rotation_euler = (rad(-28 + (12 if k % 2 else -6)), rad(10 * (1 if i % 2 else -1)), 0)
            pole.keyframe_insert("rotation_euler", frame=max(1, F(t + i * 0.3)))
        poles.append(pole)
    lan = K.prim("B", (0.09, 0.09, 0.14), DUR + Vector((0.6, 6.0, 1.3)), m=M["lantern"], name="lantern")
    K.light("POINT", DUR + Vector((0.6, 5.8, 1.5)), 260, (1.0, 0.55, 0.22), size=0.08, name="lantern_l")
    K.light("AREA", DUR + Vector((-4, -2, 7)), 900, (0.55, 0.72, 1.0), size=(4, 14), name="dur_moonkey", target=DUR + Vector((0, 0, 0.8)))
    K.light("SPOT", DUR + Vector((6, 0, 3)), 1500, (0.4, 0.75, 1.0), size=0.2, name="dur_rim", target=DUR + Vector((0, 0, 1.2)), spot=70)
    K.light("POINT", DUR + Vector((-0.6, -6.0, 1.4)), 70, (1.0, 0.55, 0.22), size=0.08, name="lantern_l2")
    K.prim("B", (0.08, 0.08, 0.12), DUR + Vector((-0.6, -6.0, 1.25)), m=M["lantern"], name="lantern2")
    del lan
    # fleet: 10 more boats crossing in the dark, each with a lantern and a squad (instances)
    sq = squad(M)
    fleet, fleet_dash = [], []
    for i in range(10):
        p = ST + Vector((-34 + (i % 5) * 17 + RNG.uniform(-3, 3), -18 + (i // 5) * 22 + RNG.uniform(-4, 4), 0))
        b = hull(f"fleet{i}", 18.3, 2.5, 0.75, M["hull_night"], p + Vector((0, 0, 0.42)), rz=90 + RNG.uniform(-12, 12), fullness=7, flat=0.35)
        inst = K.link(bpy.data.objects.new(f"squad{i}", None))
        inst.instance_type, inst.instance_collection = "COLLECTION", sq
        inst.location, inst.rotation_euler = p + Vector((0, 0, 0.05)), (0, 0, b.rotation_euler.z - rad(90))
        K.prim("B", (0.08, 0.08, 0.12), p + Vector((0.4, 5.5, 1.3)), m=M["lantern"], name="flantern")
        K.light("POINT", p + Vector((0.4, 5.4, 1.5)), 90, (1.0, 0.55, 0.22), size=0.08, name="fleet_lamp")
        bob(b, 0.03, 0.8, 0.05, i)
        fleet.append(b)
        # crossing paths: cyan dashes from the near shore to the far shore
        fleet_dash.extend(dashed(M["cyan"], (p.x, p.y - 12, 0), (p.x + RNG.uniform(-3, 3), p.y + 16, 0), n=12, w=0.35, z=0.25))
    return {"durham": dh, "men": men, "poles": poles, "dash": fleet_dash}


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
    sc.view_settings.exposure = -0.3
    wo = world(sc)
    K.G["font"] = K.font()
    sc.render.film_transparent = False
    sc.cycles.transparent_max_bounces = 64

    def phm(aid, sc_, tint, col):  # Poly Haven CC0 texture; plain colour if the download fails (offline test)
        try:
            return K.phmat(aid, sc_, tint=tint)
        except Exception as e:
            print("WARN phmat", aid, str(e)[:80])
            return K.mat(aid, col, 0.6)
    M = {"floor": phm("wood_floor_deck", 1.0, (0.8, 0.62, 0.45), (0.3, 0.18, 0.1)),
         "plaster": phm("painted_plaster_wall", 1.5, (0.95, 0.82, 0.62), (0.62, 0.52, 0.4)),
         "wood": K.mat("wood", (0.33, 0.2, 0.11), 0.6), "wood_dark": K.mat("wood_dark", (0.14, 0.08, 0.045), 0.5),
         "gold": K.mat("gold", (0.95, 0.68, 0.28), 0.28, metal=1.0), "gold2": K.mat("gold2", (0.75, 0.5, 0.2), 0.35, metal=1.0),
         "brass": K.mat("brass", (0.8, 0.56, 0.25), 0.3, metal=1.0), "glass": K.mat("glass", (0.6, 0.75, 0.7), 0.05, trans=0.9),
         "lamp_glow": K.emis("lamp_glow", (1.0, 0.6, 0.25), 14), "canvas": K.mat("canvas", (0.82, 0.76, 0.62), 0.85),
         "plaster_bust": K.mat("bust", (0.86, 0.84, 0.8), 0.6), "rug": K.mat("rug", (0.45, 0.06, 0.05), 0.9),
         "book1": K.mat("book1", (0.3, 0.05, 0.04), 0.6), "book2": K.mat("book2", (0.05, 0.16, 0.2), 0.6),
         "window": K.emis("window", (0.75, 0.85, 1.0), 3.0), "rag": K.mat("rag", (0.7, 0.66, 0.6), 0.9),
         "p_red": K.mat("p_red", (0.7, 0.04, 0.03), 0.3, coat=0.6), "p_gold": K.mat("p_gold", (0.95, 0.6, 0.1), 0.3, coat=0.6),
         "p_blue": K.mat("p_blue", (0.04, 0.14, 0.55), 0.3, coat=0.6), "p_white": K.mat("p_white", (0.9, 0.9, 0.86), 0.3, coat=0.6),
         "p_brown": K.mat("p_brown", (0.3, 0.15, 0.06), 0.3, coat=0.6), "p_sky": K.mat("p_sky", (0.35, 0.65, 0.95), 0.3, coat=0.6),
         "paper": K.mat("paper", (0.92, 0.86, 0.7), 0.8), "ink": K.mat("ink", (0.06, 0.04, 0.03), 0.6),
         "cyan": K.emis("cyan", (0.2, 0.9, 1.0), 6.0), "red": K.emis("redx", (1.0, 0.08, 0.05), 8.0),
         "water_sun": K.mat("water_sun", (0.04, 0.12, 0.16), 0.16), "water_night": K.mat("water_night", (0.008, 0.016, 0.024), 0.08),
         "ice": K.mat("ice", (0.72, 0.84, 0.92), 0.35, coat=0.4), "snow": K.mat("snow", (0.92, 0.9, 0.95), 0.7),
         "snow_night": K.mat("snow_night", (0.32, 0.36, 0.45), 0.8), "pine": K.mat("pine", (0.04, 0.08, 0.06), 0.8),
         "pine_night": K.mat("pine_night", (0.01, 0.015, 0.02), 0.9), "cloud": K.emis("cloud", (1.0, 0.62, 0.45), 1.6),
         "hull": K.mat("hull", (0.24, 0.15, 0.08), 0.55), "hull_night": K.mat("hull_night", (0.07, 0.05, 0.035), 0.6),
         "felt": K.mat("felt", (0.02, 0.02, 0.025), 0.85), "iron": K.mat("iron", (0.1, 0.1, 0.11), 0.4, metal=0.8),
         "cloakA": K.mat("cloakA", (0.06, 0.07, 0.1), 0.9), "cloakB": K.mat("cloakB", (0.12, 0.09, 0.06), 0.9),
         "skin_dark": K.mat("skin_dark", (0.3, 0.2, 0.15), 0.6), "lantern": K.emis("lantern", (1.0, 0.6, 0.25), 25),
         "coat_blue": K.mat("coat_blue", (0.03, 0.06, 0.2), 0.85), "coat_brown": K.mat("coat_brown", (0.2, 0.12, 0.06), 0.85),
         "coat_buff": K.mat("coat_buff", (0.55, 0.45, 0.3), 0.85), "coat_green": K.mat("coat_green", (0.08, 0.13, 0.08), 0.85),
         "cloak_gen": K.mat("cloak_gen", (0.05, 0.06, 0.13), 0.8), "shoe": K.mat("shoe", (0.03, 0.025, 0.02), 0.5),
         "snowflake": K.emis("snowflake", (0.85, 0.9, 1.0), 1.2)}
    M["flag"] = flag_material()

    # ---- lights: golden sunrise (painting), cold night (storm)
    sun = K.link(bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")))
    sun.data.energy, sun.data.angle, sun.data.color = 4.0, rad(3), (1.0, 0.62, 0.32)
    sun.rotation_euler = (rad(85), 0, rad(208))  # low, behind the boat, 28 deg off-axis
    moon = K.link(bpy.data.objects.new("moon", bpy.data.lights.new("moon", "SUN")))
    moon.data.energy, moon.data.color = 0.9, (0.55, 0.7, 1.0)
    moon.rotation_euler = (rad(40), rad(20), rad(40))
    K.light("AREA", BOAT + Vector((3, -8, 5)), 1600, (1.0, 0.8, 0.62), size=4, name="paint_key", target=BOAT + Vector((0, 0, 1.4)))

    stu = studio(M)
    pw = paint_world(M)
    sw = storm_world(M)

    # ---- painted crew (MPFB): general, flag bearer, 6 rowers
    crew = []
    gen = K.char("VIC", TAG)
    dress(gen, M, M["coat_blue"])
    ga = place(gen, BOAT + Vector((1.7, 0.0, 0.95)), 90, general)
    hat_on(ga, M)
    crew.append(ga)
    fb = K.char("DET", TAG)
    dress(fb, M, M["coat_brown"])
    fa = place(fb, BOAT + Vector((-0.6, 0.2, 0.92)), 90, flag_bearer)
    hat_on(fa, M)
    crew.append(fa)
    K.upd()
    pole_base = BOAT + Vector((-0.35, 0.25, 0.1))
    pole_top = BOAT + Vector((-1.35, 0.28, 4.4))
    pv = pole_top - pole_base
    pole = K.prim("C", (0.03, 0.03, pv.length / 2), (pole_base + pole_top) / 2, m=M["wood"], name="flagpole", verts=10)
    pole.rotation_euler = pv.to_track_quat("Z", "Y").to_euler()
    flag = make_flag(M["flag"], pole_top)
    for o in (pole, flag):
        o.parent = pw["hull"]
        o.matrix_parent_inverse = pw["hull"].matrix_world.inverted()
    coats = [M["coat_blue"], M["coat_brown"], M["coat_buff"], M["coat_green"], M["coat_blue"], M["coat_brown"]]
    rows = [(-2.95, -0.55), (-2.85, 0.55), (-1.9, 0.5), (0.5, -0.5), (2.65, -0.55), (2.75, 0.55)]
    for i, (cid, (x, y)) in enumerate(zip(("DET", "VIC", "DET", "VIC", "DET", "VIC"), rows)):
        ch = K.char(cid, TAG)
        dress(ch, M, coats[i])
        a = place(ch, BOAT + Vector((x, y, 0.45)), -90, lambda arm: rower(arm, 0))
        A = snap(a)
        K.pose_reset(a)
        rower(a, 1)
        B = snap(a)
        key_cycle(a, A, B, 1.7, D, ph=i * 0.12)
        sc.frame_set(1)
        hat_on(a, M)
        oar_dir = Vector((0.15, 1.0 if y > 0 else -1.0, -0.42)).normalized()
        hp = K.bone_world(a, "hand_r")
        oar = K.prim("C", (0.025, 0.025, 1.7), hp + oar_dir * 1.25, m=M["wood"], name="oar", verts=8)
        oar.rotation_euler = oar_dir.to_track_quat("Z", "Y").to_euler()
        K.bone_parent(oar, a, "hand_r")
        crew.append(a)
    K.upd()
    for a in crew:  # crew rides the bobbing boat
        mw = a.matrix_world.copy()
        a.parent = pw["hull"]
        a.matrix_world = mw
    bpy.context.scene.frame_set(1)

    # ---- painting-world props for the flag / boat beats
    xm = K.poly("redX", K.x_pts(0.55), 0.03, M["red"], loc=pole_top + Vector((-0.95, -0.9, -0.55)), rot=(rad(90), 0, 0))
    K.pop(xm, S("flag")[0] + (W[19]["t0"] - S("flag")[0]), S("flag")[1])
    ft = tag("STARS & STRIPES\nADOPTED JUNE 1777", pole_top + Vector((-0.2, -1.3, -1.6)), 0, M, size=0.12)
    K.pop(ft, W[24]["t0"] - 0.2, S("flag")[1])
    bt = tag("THIS BOAT?", BOAT + Vector((-1.5, -1.6, 1.4)), 0, M, size=0.2)
    K.pop(bt, S("boat")[0] + 0.15, S("boat")[1])
    bh = K.hull(pw["hull"], K.fx("boatglow", (1.0, 0.15, 0.08), 10.0), 0.03)
    bh.animation_data_clear()  # the copy inherited the bob drivers (would double the offset)
    K.show(bh, spans("boat"))
    for k in ("tag1", "tag2", "rewind"):
        K.pop(stu[k], S("years")[0] + (0.15 if k == "tag1" else 0.55), S("years")[1])

    # ---- storm-world graphics
    Mn = dict(M, paper=K.emis("paper_night", (0.95, 0.88, 0.7), 1.4))
    ct = tag("CHRISTMAS NIGHT\nDEC 25, 1776", DUR + Vector((-3.2, -9.0, 2.6)), 0, Mn, size=0.32)
    K.pop(ct, W[33]["t0"] - 0.1, S("storm")[1])
    dim_root = K.empty("dim60", DUR + Vector((1.9, 0, 1.25)))
    bar = K.prim("B", (0.05, 9.15, 0.05), (0, 0, 0), m=M["cyan"], name="dimbar", parent=dim_root)
    for s_ in (-1, 1):
        K.poly("dimhead", [(0, 0.5), (-0.25, 0), (0.25, 0)], 0.05, M["cyan"], loc=(0, s_ * 9.15, 0), rot=(rad(90), 0, rad(0 if s_ > 0 else 180)), parent=dim_root)
    lab = K.text3d("60 FT", 1.1, M["cyan"], (0.4, 6.0, 0.9), (rad(90), 0, rad(90)), parent=dim_root, extrude=0.03)
    t0d, t1d = S("durham")
    K.kscale(dim_root, [(1, 0.0), (F(t0d), 0.0), (F(t0d) + 1, 0.001)])
    bar.scale = (1, 0.0, 1)
    bar.keyframe_insert("scale", frame=F(t0d))
    bar.scale = (1, 1, 1)
    bar.keyframe_insert("scale", frame=F(W[56]["t0"]))
    K.kscale(dim_root, [(F(t0d) + 2, 1.0), (F(t1d) - 1, 1.0), (F(t1d), 0.0)])
    K.pop(lab, W[56]["t0"], t1d)
    st = tag("ABOUT 2,400 SOLDIERS", ST + Vector((0, -4, 12)), 0, Mn, size=1.7)
    st.rotation_euler = (rad(-60), 0, 0)
    for o in sw["dash"]:
        K.show(o, spans("fleet"))
    K.pop(st, W[60]["t0"] - 0.1, S("fleet")[1])

    # ---- snow / sleet: storm world everywhere, painting world only during the brush swap (masked)
    snow_gn("snow_storm", (ST.x - 30, -30, -1), (ST.x + 30, 30, 22), 26000, M["snowflake"], speed=2.2, wind=1.4, stretch=4.0)
    m_sw, nt_sw, out_sw = nmat("snow_swap")
    geo = nt_sw.nodes.new("ShaderNodeNewGeometry")
    sp_ = nt_sw.nodes.new("ShaderNodeSeparateXYZ")
    nt_sw.links.new(geo.outputs["Position"], sp_.inputs[0])
    kx = value_node(nt_sw, "KX", 10.0)
    ratio = math_node(nt_sw, "DIVIDE", sp_.outputs["X"], math_node(nt_sw, "SUBTRACT", sp_.outputs["Y"], None, vb=8.0))
    vis_ = math_node(nt_sw, "GREATER_THAN", ratio, kx.outputs[0])
    em = nt_sw.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value, em.inputs["Strength"].default_value = (0.85, 0.9, 1.0, 1), 1.4
    tr_ = nt_sw.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt_sw.nodes.new("ShaderNodeMixShader")
    nt_sw.links.new(vis_, mx.inputs[0])
    nt_sw.links.new(tr_.outputs[0], mx.inputs[1])
    nt_sw.links.new(em.outputs[0], mx.inputs[2])
    nt_sw.links.new(mx.outputs[0], out_sw.inputs[0])
    sws = snow_gn("snow_swap", (-14, 9.5, -1), (14, 30, 14), 9000, m_sw, speed=2.2, wind=1.4, stretch=4.0)
    K.show(sws, spans("swap"))

    # ---- the brush that paints sunrise over the storm (swap shot)
    a_, b_ = S("swap")
    brush = K.empty("bigbrush", BOAT + Vector((-1.4, -5.6, 1.15)))
    K.prim("C", (0.022, 0.022, 0.42), (0, 0, 0.56), m=M["wood_dark"], parent=brush, name="handle", verts=12)
    K.prim("C", (0.032, 0.032, 0.07), (0, 0, 0.08), m=M["brass"], parent=brush, name="ferrule", verts=12)
    bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=0.045, radius2=0.012, depth=0.2, location=(0, 0, -0.1), rotation=(rad(180), 0, 0))
    br = bpy.context.object
    br.parent = brush
    br.location = (0, 0, -0.08)
    br.data.materials.append(M["p_gold"])
    brush.rotation_euler = (0, rad(-25), 0)
    stroke = K.prim("B", (1.3, 0.005, 0.02), BOAT + Vector((-1.4, -5.55, 0.97)), m=K.emis("stroke", (1.0, 0.62, 0.25), 3.0), name="stroke")
    xs = [(-1.5, a_), (1.2, b_ - 0.2)]
    for x, t in xs:
        brush.location.x = x
        brush.keyframe_insert("location", frame=F(t))
    stroke.scale = (0.0, 1, 1)
    stroke.location.x = BOAT.x - 1.5
    stroke.keyframe_insert("scale", frame=F(a_))
    stroke.keyframe_insert("location", frame=F(a_))
    stroke.scale = (1.0, 1, 1)
    stroke.location.x = BOAT.x - 0.15
    stroke.keyframe_insert("scale", frame=F(b_ - 0.2))
    stroke.keyframe_insert("location", frame=F(b_ - 0.2))
    for o in (brush, stroke):
        for fc in K.fcurves(o):
            for k in fc.keyframe_points:
                k.interpolation = "LINEAR"
    K.show(brush, spans("swap"))
    K.show(stroke, spans("swap"))

    # ---- world/sky + sun per shot
    nt = wo.node_tree
    storm_sh = spans("storm", "ice", "durham", "fleet")
    keys = [(1, 0.0)]
    for t0, t1 in storm_sh:
        keys += [(F(t0) - 1, 0.0), (F(t0), 1.0), (F(t1) - 1, 1.0), (F(t1), 0.0)]
    key_val(nt, "STORM", keys, "CONSTANT")
    key_val(nt, "SPLIT", [(1, 0.0), (F(a_) - 1, 0.0), (F(a_), 1.0), (F(b_) - 1, 1.0), (F(b_), 0.0)], "CONSTANT")
    thk = [(1, 1.0), (F(a_) - 1, 1.0)]
    nk = [(1, 10.0), (F(a_) - 1, 10.0)]
    for i in range(7):
        u = i / 6
        t = a_ + u * (b_ - 0.2 - a_)
        bx = -1.5 + 2.7 * u + 0.1
        thk.append((F(t), bx / math.sqrt(bx * bx + 6.25) * 0.98))
        nk.append((F(t), bx / 2.5))
    thk.append((F(b_), 1.0))
    key_val(nt, "TH", thk, "LINEAR")
    key_val(nt_sw, "KX", nk, "LINEAR")
    K.hide_during(sun, storm_sh)
    K.show(moon, storm_sh)
    sun.data.energy = 4.0
    sun.data.keyframe_insert("energy", frame=F(a_) - 1)
    sun.data.energy = 0.6
    sun.data.keyframe_insert("energy", frame=F(a_))
    sun.data.energy = 4.0
    sun.data.keyframe_insert("energy", frame=F(b_ - 0.2))

    # ---------------------------------------------------------------- cameras
    gh = K.bone_world(ga, "head")
    a, b = S("legend")  # HOOK: inside the painting at the general + flag, fly backwards through the canvas into the studio
    K.cam_shot("legend", a, b, [(0.0, BOAT + Vector((3.0, -3.4, 1.1)), gh + Vector((-1.3, 0, 0.9))),
                                (0.35, BOAT + Vector((1.2, -7.5, 2.2)), gh + Vector((-1.0, 0, 0.7))),
                                (0.62, Vector((0.0, 3.0, 2.45)), Vector((0, 16, 2.0))),
                                (1.0, Vector((0.6, -3.6, 2.0)), Vector((0, 4, 2.4)))], lens=(28, 20), fstop=4.0,
               focus=[(0.0, gh), (0.6, Vector((0, 4.0, 2.4)))], noise=1.0)
    a, b = S("years")
    K.cam_shot("years", a, b, [(0.0, Vector((-3.9, 1.0, 2.2)), Vector((-2.4, 3.7, 3.3))),
                               (1.0, Vector((-0.4, 1.9, 2.4)), Vector((0.2, 3.7, 3.0)))], lens=(28, 34), fstop=2.8,
               focus=[(0.0, Vector((-3.05, 3.7, 3.6))), (0.5, Vector((-1.0, 3.6, 2.9))), (1.0, Vector((0.95, 3.6, 2.95)))], whip_in=70)
    a, b = S("flag")
    fc_ = pole_top + Vector((-0.95, 0, -0.5))
    K.cam_shot("flag", a, b, [(0.0, fc_ + Vector((-1.6, -2.4, -0.4)), fc_ + Vector((-0.4, 0, 0))),
                              (0.3, fc_ + Vector((-0.2, -2.6, -0.2)), fc_),
                              (0.55, fc_ + Vector((0.4, -3.2, -0.5)), fc_ + Vector((0.2, 0, -0.6))),
                              (0.82, fc_ + Vector((0.7, -3.4, -0.8)), fc_ + Vector((0.4, 0, -0.4))),
                              (1.0, fc_ + Vector((0.6, -3.2, -0.6)), fc_ + Vector((2.0, 30, 14)))], lens=(40, 30), fstop=2.8,
               focus=[(0.0, fc_), (0.6, fc_ + Vector((0.6, -1.3, -1.1))), (0.85, fc_)], whip_in=-75)
    a, b = S("storm")
    K.cam_shot("storm", a, b, [(0.0, DUR + Vector((-5.0, -16, 5.5)), DUR + Vector((0, 20, 16))),
                               (0.45, DUR + Vector((-4.2, -14.5, 3.6)), DUR + Vector((0, 0, 1.5))),
                               (1.0, DUR + Vector((-4.2, -12.5, 2.0)), DUR + Vector((0, -5, 1.0)))], lens=(24, 30), fstop=4.0,
               focus=[(0.0, DUR + Vector((-2.6, -6, 3.2))), (0.6, DUR + Vector((0, -5, 1.2)))], noise=1.3)
    a, b = S("ice")
    bow = DUR + Vector((0, 9.2, 0.2))
    floe = K.prim("S", (1.3, 1.0, 0.16), bow + Vector((4.5, 1.2, -0.12)), m=M["ice"], name="hero_floe", verts=10)
    hit_t = a + 0.55
    for t, x in ((a - 0.3, 5.0), (hit_t, 1.25), (hit_t + 0.25, 1.05), (b + 0.3, 0.9)):
        floe.location.x = bow.x + x
        floe.keyframe_insert("location", frame=F(t))
    spray = []
    for i in range(30):
        s_ = K.prim("S", (0.03, 0.03, 0.03), bow + Vector((1.1, RNG.uniform(-0.3, 0.6), 0.1)), m=M["snowflake"], name="spray", verts=6)
        s_.keyframe_insert("location", frame=F(hit_t))
        s_.location += Vector((RNG.uniform(0.2, 1.0), RNG.uniform(-0.8, 0.8), RNG.uniform(0.4, 1.3)))
        s_.keyframe_insert("location", frame=F(hit_t) + 10)
        K.pop(s_, hit_t, hit_t + 0.6, s=1.0)
        spray.append(s_)
    K.cam_shot("ice", a, b, [(0.0, bow + Vector((2.4, -1.8, 0.35)), bow + Vector((1.6, 0.6, 0.0))),
                             (1.0, bow + Vector((2.0, -1.2, 0.5)), bow + Vector((1.1, 0.5, 0.1)))], lens=(35, 45), fstop=2.2,
               focus=[(0.0, bow + Vector((2.6, 1.0, 0))), (0.45, bow + Vector((1.3, 0.8, 0)))], shake=(hit_t,), whip_in=-70)
    a, b = S("boat")
    K.cam_shot("boat", a, b, [(0.0, BOAT + Vector((-5.5, -5.5, 2.6)), BOAT + Vector((0, 0, 1.0))),
                              (1.0, BOAT + Vector((-2.0, -7.2, 2.0)), BOAT + Vector((0, 0, 1.0)))], lens=(28, 30), fstop=5.6,
               focus=BOAT + Vector((0, -0.8, 1.0)), whip_in=80)
    a, b = S("durham")
    K.cam_shot("durham", a, b, [(0.0, DUR + Vector((4.6, -10.5, 1.3)), DUR + Vector((0.5, -4, 1.0))),
                                (1.0, DUR + Vector((5.4, 6.0, 2.2)), DUR + Vector((0.4, 9.5, 0.8)))], lens=(22, 24), fstop=4.0,
               focus=[(0.0, DUR + Vector((1.2, -5, 1))), (1.0, DUR + Vector((1.2, 6, 1)))], whip_in=-80, noise=1.2)
    a, b = S("fleet")
    K.cam_shot("fleet", a, b, [(0.0, ST + Vector((-6, -30, 46)), ST + Vector((0, 0, 0))),
                               (1.0, ST + Vector((6, -24, 34)), ST + Vector((2, 2, 0)))], lens=(24, 28), fstop=11, noise=0.5,
               focus=ST, whip_in=70)
    a, b = S("swap")
    K.cam_shot("swap", a, b, [(0.0, BOAT + Vector((-0.4, -8.3, 1.8)), BOAT + Vector((-0.2, 0, 1.6))),
                              (1.0, BOAT + Vector((0.1, -7.6, 1.85)), BOAT + Vector((0.1, 0, 1.7)))], lens=(24, 26), fstop=4.0,
               focus=BOAT + Vector((0.5, 0, 1.5)), whip_in=-75)
    a, b = S("loop")
    K.cam_shot("loop", a, b, [(0.0, Vector((-0.8, -3.8, 2.0)), Vector((0, 4, 2.4))),
                              (0.4, Vector((0.0, 2.8, 2.45)), Vector((0, 16, 2.1))),
                              (1.0, BOAT + Vector((3.0, -3.4, 1.1)), gh + Vector((-1.3, 0, 0.9)))], lens=(20, 28), fstop=4.0,
               focus=[(0.0, Vector((0, 4, 2.4))), (0.5, gh)], whip_in=70)

    cap = K.captions_ref(sc, W, D, proj.get("hook_text", "3 LIES IN\nONE PAINTING"), ("3", "LIES"), 3.0)
    K.compositor(sc, cap)
    print(f"BUILD_OK objects={len(bpy.data.objects)} frames={sc.frame_end} D={D} shots={len(K.G['shots'])}")
