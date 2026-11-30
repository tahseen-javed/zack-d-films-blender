"""CONTENT-20261130-0003 "The Molasses Wave" - type D POV history short built to REFERENCE_12 / CLAUDE.md 15.

One location, Commercial Street (Boston North End), 15 January 1919, bright winter noon:
- STREET: cobbled street between brick warehouses, elevated railway overhead, the 50 ft molasses tank in its yard.
- The wave: a lofted, churning molasses surge 25 ft tall moving at 35 mph (15.6 m/s, real speed) with spray,
  tumbling barrels and crates; flood sheet afterwards; frost + snow for the freeze; sunset for the toll.
- XR (x = 3000): X-ray cutaway of the tank on a high-key set for "2.3 million gallons".
- LK (y = 3000): close set of the grey tank wall with leak streaks, painted brown by a roller.
People are MPFB (CC0) characters in 1919 hats; trapped people carry a red outline (victim rule), no gore.
Captions 15.4, 3-second hook text 15.14.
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
RNG = random.Random(1919)
TAG = "kit-chars-v2"
T = Vector((0.0, 24.0, 0.0))        # tank centre (r 13.7 m = 90 ft, h 15.2 m = 50 ft)
TR, TH = 13.7, 15.2
XR = Vector((3000.0, 0.0, 0.0))     # x-ray cutaway set
LK = Vector((0.0, 3000.0, 0.0))     # leak wall set
J = Vector((-3.95, -6.35, 1.15))     # molasses jar on the grocer's barrel
V = 15.6                            # 35 mph in m/s
G_S = {}


def S(n):
    return G_S[n]


def spans(*names):
    return [S(n) for n in names]


# ---------------------------------------------------------------- small helpers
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
    for fc in K.fcurves(nt):
        if name in fc.data_path:
            for k in fc.keyframe_points:
                k.interpolation = interp


def set_interp(o, mode, path=None):
    for fc in K.fcurves(o):
        if path is None or fc.data_path == path:
            for k in fc.keyframe_points:
                k.interpolation = mode


def track(o, segs, base=None):
    """segs: [(t0, t1, x0, x1)] - linear moves along X inside shots, jumps at cuts."""
    base = Vector(base or o.location)
    for t0, t1, x0, x1 in segs:
        fa, fb = F(t0), F(t1) - 1
        for f in (fa, fb):
            x = x0 + (x1 - x0) * ((f - 1) / K.G["fps"] - t0) / max(1e-3, t1 - t0)
            o.location = base + Vector((x, 0, 0))
            o.keyframe_insert("location", frame=max(1, f))
    set_interp(o, "LINEAR", "location")


def boxes(name, items, mats, parent=None):
    """One mesh from many boxes: items = (x0, x1, y0, y1, z0, z1, material_index)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    for x0, x1, y0, y1, z0, z1, mi in items:
        r = bmesh.ops.create_cube(bm, size=1.0)
        fs = set()
        for v in r["verts"]:
            v.co.x = x0 + (v.co.x + 0.5) * (x1 - x0)
            v.co.y = y0 + (v.co.y + 0.5) * (y1 - y0)
            v.co.z = z0 + (v.co.z + 0.5) * (z1 - z0)
            fs.update(v.link_faces)
        for f in fs:
            f.material_index = mi
    bm.to_mesh(me)
    bm.free()
    for m in mats:
        me.materials.append(m)
    o = K.link(bpy.data.objects.new(name, me))
    o.parent = parent
    return o


def lathe(name, prof, m, loc, segs=40, cap=True):
    """Surface of revolution around Z from [(r, z)] (bottom to top)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = [[bm.verts.new((r * math.cos(2 * math.pi * i / segs), r * math.sin(2 * math.pi * i / segs), z)) for i in range(segs)]
             for r, z in prof]
    for a, b in zip(rings, rings[1:]):
        for i in range(segs):
            bm.faces.new((a[i], a[(i + 1) % segs], b[(i + 1) % segs], b[i]))
    if cap:
        bm.faces.new(list(reversed(rings[0])))
        bm.faces.new(rings[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    o = K.link(bpy.data.objects.new(name, me))
    o.location = loc
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    return o


def arc(name, r, a0, a1, z0, z1, m, center, segs=48, origin=None, th=0.06):
    """Curved wall segment (angles in degrees), optional pivot origin (for hinged panels)."""
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    org = Vector(origin) if origin is not None else Vector(center)
    cols = []
    for i in range(segs + 1):
        a = rad(a0 + (a1 - a0) * i / segs)
        p = Vector(center) + Vector((r * math.cos(a), r * math.sin(a), 0)) - org
        cols.append((bm.verts.new((p.x, p.y, z0)), bm.verts.new((p.x, p.y, z1))))
    for (a, b), (c, d) in zip(cols, cols[1:]):
        bm.faces.new((a, c, d, b))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    bm.to_mesh(me)
    bm.free()
    o = K.link(bpy.data.objects.new(name, me))
    o.location = org
    me.materials.append(m)
    so = o.modifiers.new("sol", "SOLIDIFY")
    so.thickness, so.offset = th, 0.0
    for p in me.polygons:
        p.use_smooth = True
    return o


def tag(body, at, rz, M, size=0.14, parent=None, ink=None):
    """Paper label tag (cream card, dark ink) with a string."""
    lines = body.split("\n")
    w = max(len(s) for s in lines) * size * 0.62 + size
    h = len(lines) * size * 1.25 + size * 0.6
    root = K.empty("tag", at, parent=parent, rot=(0, 0, rad(rz)))
    th = 0.028 * size
    K.box(-w / 2, w / 2, -th, th, -h / 2, h / 2, M["paper"], parent=root, bevel=min(0.003, th * 0.5), name="tag_card")
    t = K.text3d(body, size, ink or M["ink"], (0, -th - 0.004 * size - 0.0005, 0), (rad(90), 0, 0), parent=root, extrude=0.001 * size * 7)
    t.data.align_y = "CENTER"
    K.prim("C", (0.003 * size * 7, 0.003 * size * 7, 0.25 * size * 7), (0, 0, h / 2 + 0.25 * size * 7), m=M["ink"], parent=root,
           name="tag_string", verts=6)
    return root


def rewind_icon(m, at, rz, s=0.35):
    root = K.empty("rewind", at, rot=(rad(90), 0, rad(rz)))
    for dx in (0.0, 0.55):
        K.poly("rw", [((-0.5 - dx) * s, 0), ((0.5 - dx) * s, 0.55 * s), ((0.5 - dx) * s, -0.55 * s)], 0.03 * s / 0.35, m, parent=root)
    return root


def arrow(m, length, w, parent=None, loc=(0, 0, 0), rot=(0, 0, 0)):
    """Flat arrow along +X in the XY plane (extruded up)."""
    pts = [(0, -w / 2), (length - w * 1.4, -w / 2), (length - w * 1.4, -w * 1.2), (length, 0), (length - w * 1.4, w * 1.2),
           (length - w * 1.4, w / 2), (0, w / 2)]
    return K.poly("arrow", pts, w * 0.3, m, loc=loc, rot=rot, parent=parent)


# ---------------------------------------------------------------- geometry nodes (deterministic, no particle cache)
def gn_points(name, pts, attrs=()):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pts], [], [])
    for an, typ, vals in attrs:
        a = me.attributes.new(an, typ, "POINT")
        for i, v in enumerate(vals):
            if typ == "FLOAT":
                a.data[i].value = v
            else:
                a.data[i].vector = v
    return K.link(bpy.data.objects.new(name, me))


def gn_tree(o, name):
    ng = bpy.data.node_groups.new(name, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    mod = o.modifiers.new("gn", "NODES")
    mod.node_group = ng
    return ng.nodes, ng.links, ng.nodes.new("NodeGroupInput"), ng.nodes.new("NodeGroupOutput")


def gm(N, L, op, a, b=None, vb=0.0, clamp=False):
    x = N.new("ShaderNodeMath")
    x.operation, x.use_clamp = op, clamp
    L.new(a, x.inputs[0])
    if b is not None:
        L.new(b, x.inputs[1])
    else:
        x.inputs[1].default_value = vb
    return x.outputs[0]


def gattr(N, name, typ):
    a = N.new("GeometryNodeInputNamedAttribute")
    a.data_type = typ
    a.inputs["Name"].default_value = name
    return a.outputs["Attribute"]


def g_instance(N, L, pts_socket, m, radius=0.05, kind="ico", scale=None, stretch=None, subdiv=1):
    if kind == "ico":
        src = N.new("GeometryNodeMeshIcoSphere")
        src.inputs["Radius"].default_value = radius
        src.inputs["Subdivisions"].default_value = subdiv
    else:
        src = N.new("GeometryNodeMeshCylinder")
        src.inputs["Vertices"].default_value = 6
        src.inputs["Radius"].default_value = radius
        src.inputs["Depth"].default_value = radius * 0.08
    geo = src.outputs["Mesh"]
    if stretch:
        tr = N.new("GeometryNodeTransform")
        tr.inputs["Scale"].default_value = stretch
        L.new(geo, tr.inputs["Geometry"])
        geo = tr.outputs[0]
    sm = N.new("GeometryNodeSetMaterial")
    sm.inputs["Material"].default_value = m
    L.new(geo, sm.inputs["Geometry"])
    ins = N.new("GeometryNodeInstanceOnPoints")
    L.new(pts_socket, ins.inputs["Points"])
    L.new(sm.outputs[0], ins.inputs["Instance"])
    if scale is not None:
        L.new(scale, ins.inputs["Scale"])
    return ins.outputs[0]


def rivets(name, pts, m, parent=None, r=0.045):
    o = gn_points(name, pts)
    N, L, gi, go = gn_tree(o, name + "_gn")
    L.new(g_instance(N, L, gi.outputs[0], m, r), go.inputs[0])
    o.parent = parent
    return o


def ballistic(name, pts, m, period=1.0, grav=9.8, r=0.08, seed=0):
    """Spray drops on parabolas, looping per point with a random phase."""
    rr = random.Random(seed)
    o = gn_points(name, pts, [("ph", "FLOAT", [rr.random() for _ in pts]),
                              ("vel", "FLOAT_VECTOR", [(rr.uniform(1.5, 6.0), rr.uniform(-1.2, 1.2), rr.uniform(1.0, 4.5)) for _ in pts]),
                              ("sz", "FLOAT", [rr.uniform(0.4, 1.5) for _ in pts])])
    N, L, gi, go = gn_tree(o, name + "_gn")
    tm = N.new("GeometryNodeInputSceneTime")
    tau = gm(N, L, "FLOORED_MODULO", gm(N, L, "ADD", tm.outputs["Seconds"], gm(N, L, "MULTIPLY", gattr(N, "ph", "FLOAT"), vb=period)), vb=period)
    vs = N.new("ShaderNodeVectorMath")
    vs.operation = "SCALE"
    L.new(gattr(N, "vel", "FLOAT_VECTOR"), vs.inputs[0])
    L.new(tau, vs.inputs["Scale"])
    cz = N.new("ShaderNodeCombineXYZ")
    L.new(gm(N, L, "MULTIPLY", gm(N, L, "MULTIPLY", tau, tau), vb=-grav / 2), cz.inputs[2])
    va = N.new("ShaderNodeVectorMath")
    va.operation = "ADD"
    L.new(vs.outputs[0], va.inputs[0])
    L.new(cz.outputs[0], va.inputs[1])
    sp = N.new("GeometryNodeSetPosition")
    L.new(gi.outputs[0], sp.inputs["Geometry"])
    L.new(va.outputs[0], sp.inputs["Offset"])
    shrink = gm(N, L, "SUBTRACT", gm(N, L, "MULTIPLY", tau, vb=-0.6 / period), vb=-1.0)
    scl = gm(N, L, "MULTIPLY", gattr(N, "sz", "FLOAT"), shrink)
    L.new(g_instance(N, L, sp.outputs[0], m, r, scale=scl, stretch=(1.0, 1.0, 2.4), subdiv=2), go.inputs[0])
    return o


def appear(name, pts, m, t0, spread, r=0.06, seed=0):
    """Flakes (frost) that pop in one by one between t0 and t0 + spread."""
    rr = random.Random(seed)
    o = gn_points(name, pts, [("ph", "FLOAT", [rr.random() for _ in pts])])
    N, L, gi, go = gn_tree(o, name + "_gn")
    tm = N.new("GeometryNodeInputSceneTime")
    st = gm(N, L, "ADD", gm(N, L, "MULTIPLY", gattr(N, "ph", "FLOAT"), vb=spread), vb=t0)
    s = gm(N, L, "MULTIPLY", gm(N, L, "SUBTRACT", tm.outputs["Seconds"], st), vb=3.0, clamp=True)
    L.new(g_instance(N, L, gi.outputs[0], m, r, kind="flake", scale=s), go.inputs[0])
    return o


def snow_gn(name, box_min, box_max, n, m, speed=1.6, wind=0.9, stretch=3.0, size=0.012):
    pts = [(RNG.uniform(box_min[0], box_max[0]), RNG.uniform(box_min[1], box_max[1]), RNG.uniform(box_min[2], box_max[2])) for _ in range(n)]
    o = gn_points(name, pts)
    N, L, gi, go = gn_tree(o, name + "_gn")
    pos = N.new("GeometryNodeInputPosition")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(pos.outputs[0], sep.inputs[0])
    tm = N.new("GeometryNodeInputSceneTime")
    H = box_max[2] - box_min[2]
    Wx = box_max[0] - box_min[0]
    z = gm(N, L, "SUBTRACT", gm(N, L, "SUBTRACT", sep.outputs["Z"], vb=box_min[2]), gm(N, L, "MULTIPLY", tm.outputs["Seconds"], vb=speed))
    z = gm(N, L, "ADD", gm(N, L, "FLOORED_MODULO", z, vb=H), vb=box_min[2])
    x = gm(N, L, "ADD", gm(N, L, "SUBTRACT", sep.outputs["X"], vb=box_min[0]), gm(N, L, "MULTIPLY", tm.outputs["Seconds"], vb=wind))
    x = gm(N, L, "ADD", gm(N, L, "FLOORED_MODULO", x, vb=Wx), vb=box_min[0])
    comb = N.new("ShaderNodeCombineXYZ")
    L.new(x, comb.inputs[0])
    L.new(sep.outputs["Y"], comb.inputs[1])
    L.new(z, comb.inputs[2])
    sp = N.new("GeometryNodeSetPosition")
    L.new(gi.outputs[0], sp.inputs["Geometry"])
    L.new(comb.outputs[0], sp.inputs["Position"])
    L.new(g_instance(N, L, sp.outputs[0], m, size, stretch=(1.0, 1.0, stretch)), go.inputs[0])
    return o


# ---------------------------------------------------------------- materials
def molasses_mat(noise_obj):
    m, nt, out = nmat("molasses")
    N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    tc.object = noise_obj
    mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (0.22, 0.9, 0.7)
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.6
    nz.inputs["Detail"].default_value = 8.0
    nz.inputs["Distortion"].default_value = 0.6
    L.new(mp.outputs[0], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.3, (0.075, 0.024, 0.005, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.72, (0.45, 0.17, 0.028, 1)
    L.new(nz.outputs["Fac"], cr.inputs["Fac"])
    b = N.new("ShaderNodeBsdfPrincipled")
    L.new(cr.outputs["Color"], b.inputs["Base Color"])
    rough = value_node(nt, "ROUGH", 0.16)
    L.new(rough.outputs[0], b.inputs["Roughness"])
    b.inputs["Coat Weight"].default_value = 0.35
    b.inputs["Coat Roughness"].default_value = 0.08
    b.inputs["Coat Tint"].default_value = (1.0, 0.62, 0.32, 1)
    b.inputs["Specular IOR Level"].default_value = 0.35
    b.inputs["Specular Tint"].default_value = (1.0, 0.7, 0.45, 1)
    bp = N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.25
    L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs[0], b.inputs["Normal"])
    L.new(b.outputs[0], out.inputs[0])
    return m


def stripes_mat(name, c1, c2, scale=1.2):
    m, nt, out = nmat(name)
    N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    wv = N.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = scale
    L.new(tc.outputs["Object"], wv.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.interpolation = "CONSTANT"
    cr.color_ramp.elements[0].color, cr.color_ramp.elements[1].color = (*c1, 1), (*c2, 1)
    cr.color_ramp.elements[1].position = 0.5
    L.new(wv.outputs["Fac"], cr.inputs["Fac"])
    b = N.new("ShaderNodeBsdfPrincipled")
    b.inputs["Roughness"].default_value = 0.8
    L.new(cr.outputs["Color"], b.inputs["Base Color"])
    L.new(b.outputs[0], out.inputs[0])
    return m


def paint_mat(name, c1, c2):
    """Matte painted steel: mottled colour + plate bump (no metallic sheen)."""
    m, nt, out = nmat(name)
    N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.35
    nz.inputs["Detail"].default_value = 9.0
    L.new(tc.outputs["Object"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color, cr.color_ramp.elements[1].color = (*c1, 1), (*c2, 1)
    L.new(nz.outputs["Fac"], cr.inputs["Fac"])
    b = N.new("ShaderNodeBsdfPrincipled")
    L.new(cr.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.55
    bp = N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.12
    L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs[0], b.inputs["Normal"])
    L.new(b.outputs[0], out.inputs[0])
    return m


def world(sc):
    w = bpy.data.worlds.new("sky")
    w.use_nodes = True
    nt = w.node_tree
    N, L = nt.nodes, nt.links
    bg = next(n for n in N if n.type == "BACKGROUND")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    day = N.new("ShaderNodeValToRGB")  # bright winter noon: pale horizon -> cyan -> deep blue
    cr = day.color_ramp
    cr.elements[0].position, cr.elements[0].color = 0.0, (0.7, 0.86, 0.96, 1)
    cr.elements[1].position, cr.elements[1].color = 0.55, (0.05, 0.28, 0.78, 1)
    cr.elements.new(0.14).color = (0.3, 0.62, 0.95, 1)
    L.new(sep.outputs["Z"], day.inputs["Fac"])
    sun = N.new("ShaderNodeValToRGB")  # sunset: orange horizon -> rose -> violet
    cs = sun.color_ramp
    cs.elements[0].position, cs.elements[0].color = 0.0, (1.0, 0.42, 0.12, 1)
    cs.elements[1].position, cs.elements[1].color = 0.6, (0.06, 0.06, 0.22, 1)
    cs.elements.new(0.1).color = (0.95, 0.3, 0.28, 1)
    cs.elements.new(0.3).color = (0.3, 0.16, 0.42, 1)
    L.new(sep.outputs["Z"], sun.inputs["Fac"])
    v = value_node(nt, "SUNSET", 0.0)
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    L.new(v.outputs[0], mix.inputs["Factor"])
    L.new(day.outputs["Color"], mix.inputs[6])
    L.new(sun.outputs["Color"], mix.inputs[7])
    L.new(mix.outputs[2], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    sc.world = w
    return w


# ---------------------------------------------------------------- the wave
PROF = [(-45, 1.1), (-32, 1.25), (-22, 1.6), (-14, 2.2), (-9, 3.0), (-6, 4.0), (-4, 5.0), (-2.5, 6.0), (-1.2, 6.9), (0, 7.45),
        (1.0, 7.6), (1.9, 7.35), (2.6, 6.8), (3.0, 6.1), (3.0, 5.4), (2.6, 4.9), (2.4, 4.4), (2.7, 3.6), (3.3, 2.6), (4.1, 1.6),
        (5.0, 0.8), (5.8, 0.25), (6.4, -0.05)]


def catmull(pts, sub=3):
    out = []
    P = [pts[0]] + pts + [pts[-1]]
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = (Vector(P[i - 1]), Vector(P[i]), Vector(P[i + 1]), Vector(P[i + 2]))
        for s in range(sub):
            t = s / sub
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(Vector(pts[-1]))
    return out


def wave_mesh(name, m, noise_obj, H=7.6, Wd=16.4, back=45.0, ny=56, xs=1.0, wob=1.0):
    prof = catmull([(max(x, -back) * xs, z * H / 7.6) for x, z in PROF if x >= -back - 1e-6] if back < 45 else
                   [(x * xs, z * H / 7.6) for x, z in PROF], 3)
    me = bpy.data.meshes.new(name)
    bm = bmesh.new()
    grid = []
    for j in range(ny + 1):
        y = -Wd / 2 + Wd * j / ny
        dx = wob * (0.9 * math.sin(y * 0.5) + 0.5 * math.sin(y * 1.3 + 0.7))
        hf = 1 + 0.07 * math.sin(y * 0.8 + 1.0)
        row = []
        for p in prof:
            w = min(1.0, max(0.0, (p.x + 6 * xs) / (6 * xs)))
            row.append(bm.verts.new((p.x + dx * w, y, p.y * hf if p.y > 0 else p.y)))
        grid.append(row)
    for a, b in zip(grid, grid[1:]):
        for i in range(len(prof) - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    bm.to_mesh(me)
    bm.free()
    o = K.link(bpy.data.objects.new(name, me))
    me.materials.append(m)
    for p in me.polygons:
        p.use_smooth = True
    tx = bpy.data.textures.get("wave_n") or bpy.data.textures.new("wave_n", "CLOUDS")
    tx.noise_scale = 2.2
    d = o.modifiers.new("dis", "DISPLACE")
    d.texture, d.strength, d.texture_coords, d.texture_coords_object = tx, 0.28, "OBJECT", noise_obj
    sb = o.modifiers.new("sub", "SUBSURF")
    sb.levels = sb.render_levels = 1
    so = o.modifiers.new("sol", "SOLIDIFY")
    so.thickness, so.offset = 0.25, -1.0
    return o


# ---------------------------------------------------------------- MPFB people
def arms_down(a):
    for s, x in ((1, "l"), (-1, "r")):
        K.aim(a, f"upperarm_{x}", (0.14 * s, 0.02, -1))
        K.aim(a, f"lowerarm_{x}", (0.08 * s, -0.18, -1))


def stand(a, lean=0.0):
    K.aim(a, "thigh_l", (0.08, -0.06, -1))
    K.aim(a, "calf_l", (0.05, 0.04, -1))
    K.aim(a, "foot_l", (0.05, -1, -0.25))
    K.aim(a, "thigh_r", (-0.08, 0.04, -1))
    K.aim(a, "calf_r", (-0.04, 0.06, -1))
    K.aim(a, "foot_r", (-0.05, -1, -0.25))
    for b, v in (("spine_01", -0.03), ("spine_02", -0.02), ("spine_03", 0.0)):
        K.aim(a, b, (0, v + lean, 1))


def walk(a, ph):
    s = 1 if ph == 0 else -1
    L_, R_ = ("l", "r") if ph == 0 else ("r", "l")
    sl, sr = (1, -1) if ph == 0 else (-1, 1)
    K.aim(a, f"thigh_{L_}", (0.06 * sl, -0.45, -1))
    K.aim(a, f"calf_{L_}", (0.04 * sl, -0.05, -1))
    K.aim(a, f"foot_{L_}", (0.05 * sl, -1, -0.15))
    K.aim(a, f"thigh_{R_}", (0.06 * sr, 0.35, -1))
    K.aim(a, f"calf_{R_}", (0.04 * sr, 0.6, -1))
    K.aim(a, f"foot_{R_}", (0.05 * sr, -1, -0.55))
    for b, v in (("spine_01", -0.06), ("spine_02", -0.05), ("spine_03", -0.02)):
        K.aim(a, b, (0, v, 1))
    K.aim(a, f"upperarm_{L_}", (0.16 * sl, 0.32, -1))
    K.aim(a, f"lowerarm_{L_}", (0.08 * sl, 0.0, -1))
    K.aim(a, f"upperarm_{R_}", (0.16 * sr, -0.36, -1))
    K.aim(a, f"lowerarm_{R_}", (0.08 * sr, -0.75, -1))
    del s


def struggle(a, ph):
    K.aim(a, "spine_01", (0, -0.18, 1))
    K.aim(a, "spine_02", (0.1 if ph else -0.1, -0.2, 1))
    K.aim(a, "head", (0.25 if ph else -0.2, -0.35, 1))
    hi, lo = (("l", "r") if ph else ("r", "l"))
    sh, sl = (1, -1) if hi == "l" else (-1, 1)
    K.aim(a, f"upperarm_{hi}", (0.45 * sh, -0.35, 0.85))
    K.aim(a, f"lowerarm_{hi}", (0.25 * sh, -0.3, 1))
    K.aim(a, f"upperarm_{lo}", (0.7 * sl, -0.5, 0.15))
    K.aim(a, f"lowerarm_{lo}", (0.4 * sl, -0.8, 0.4))


def dress(ch, coat):
    for o in ch["meshes"]:
        if any(k in o.name.lower() for k in ("suit", "shirt", "pants", "jacket")):
            o.data.materials.clear()
            o.data.materials.append(coat)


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


def cycle_char(ch, at, rz, fa, fb, period, D, ph=0.0):
    a = place(ch, at, rz, fa)
    A = snap(a)
    K.pose_reset(a)
    fb(a)
    B = snap(a)
    key_cycle(a, A, B, period, D, ph)
    bpy.context.scene.frame_set(1)
    return a


def hat(a, M, kind="bowler"):
    hw = K.bone_world(a, "head")
    ht = K.bone_world(a, "head", tail=True)
    root = K.empty("hat", ht + (ht - hw).normalized() * 0.0 + Vector((0, 0, -0.02)))
    if kind == "bowler":
        K.prim("S", (0.105, 0.115, 0.085), (0, 0, 0.0), m=M["felt"], parent=root, name="bowler", verts=20)
        K.prim("C", (0.16, 0.17, 0.006), (0, 0, -0.015), m=M["felt"], parent=root, name="brim", verts=24)
    else:
        K.prim("S", (0.11, 0.12, 0.055), (0, -0.01, 0.0), m=M["cap"], parent=root, name="cap", verts=20)
        K.prim("S", (0.08, 0.06, 0.012), (0, -0.12, -0.02), m=M["cap"], parent=root, name="visor", verts=16)
    root.rotation_euler = (0, 0, a.rotation_euler.z)
    K.bone_parent(root, a, "head")
    return root


# ---------------------------------------------------------------- sets
def street_set(M):
    K.box(-95, 155, -6, 6, -0.1, 0.0, M["cobble"], name="road", bevel=0)
    K.box(-95, 155, 6, 8, -0.1, 0.15, M["walk"], name="walk_n", bevel=0)
    K.box(-95, 155, -8, -6, -0.1, 0.15, M["walk"], name="walk_s", bevel=0)
    K.box(-18, 18, 8, 46, -0.1, 0.02, M["yard"], name="yard", bevel=0)
    K.box(-400, 400, 46, 500, -0.6, -0.5, M["harbor"], name="harbor", bevel=0)
    K.box(-400, -95, -400, 46, -0.1, 0.0, M["walk"], name="ground_w", bevel=0)
    K.box(155, 400, -400, 46, -0.1, 0.0, M["walk"], name="ground_e", bevel=0)
    K.box(-95, 155, -400, -8, -0.1, 0.0, M["walk"], name="ground_s", bevel=0)
    K.box(-95, 155, 8, 46, -0.1, 0.0, M["walk"], name="ground_n", bevel=0)
    # ---- brick rows (one mesh per side): bodies, windows, trims, shopfronts, awnings, roof snow
    mats = [M["brickA"], M["brickB"], M["brickC"], M["win"], M["trim"], M["door"], M["lit"], M["snow"], M["awning"], M["awning2"]]
    for side, ranges in ((-1, [(-95, 155)]), (1, [(-95, -18), (18, 155)])):
        items = []
        for x0r, x1r in ranges:
            x = x0r
            while x < x1r - 4:
                w = min(x1r - x, RNG.choice((9.0, 11.0, 12.0, 14.0)))
                h = RNG.choice((9.6, 12.8, 12.8, 16.0, 19.2))
                bi = RNG.randrange(3)
                f = 8.0 * side  # facade plane
                d = 12.0
                y0, y1 = (f, f + d) if side > 0 else (f - d, f)
                items.append((x, x + w, y0, y1, 0, h, bi))
                def out(d0, d1, f=f, side=side):  # y-range d0..d1 metres in front of the facade (toward the street)
                    return (f - d1, f - d0) if side > 0 else (f + d0, f + d1)
                yf0, yf1 = out(0.0, 0.05)
                yt0, yt1 = out(0.0, 0.16)
                items.append((x - 0.1, x + w + 0.1, *out(-0.3, 0.45), h - 0.6, h, 4))
                items.append((x, x + w, y0, y1, h, h + 0.18, 7))
                nwin = max(2, int((w - 1.6) / 2.6))
                for k in range(1, int(h / 3.2)):
                    z = k * 3.2 + 0.9
                    for i in range(nwin):
                        cx = x + 1.3 + (w - 2.6) * (i + 0.5) / nwin
                        lit = 6 if RNG.random() < 0.18 else 3
                        items.append((cx - 0.55, cx + 0.55, yf0, yf1, z, z + 1.75, lit))
                        items.append((cx - 0.68, cx + 0.68, yt0, yt1, z - 0.18, z, 4))
                        items.append((cx - 0.68, cx + 0.68, yt0, yt1, z + 1.75, z + 1.95, 4))
                # ground floor: shop window, door, awning
                items.append((x + 1.0, x + w * 0.55, yf0, yf1, 0.6, 2.7, 3 if RNG.random() < 0.6 else 6))
                items.append((x + w * 0.62, x + w * 0.62 + 1.2, yf0, yf1, 0.15, 2.5, 5))
                items.append((x + 0.6, x + w * 0.6, yt0, yt1, 2.75, 3.0, 4))
                if RNG.random() < 0.7:
                    items.append((x + 0.8, x + w * 0.58, *out(0.0, 1.4), 3.05, 3.25, 8 if RNG.random() < 0.5 else 9))
                x += w
        boxes("row_n" if side > 0 else "row_s", items, mats)
    # ---- tank yard fence, telephone poles, snow piles
    fence = []
    for x in range(-18, 19, 2):
        if -3 < x < 3:
            continue
        fence.append((x - 0.06, x + 0.06, 8.5, 8.62, 0, 1.3, 0))
    fence += [(-18, -3, 8.52, 8.6, 0.9, 1.0, 0), (3, 18, 8.52, 8.6, 0.9, 1.0, 0), (-18, -3, 8.52, 8.6, 0.3, 0.4, 0), (3, 18, 8.52, 8.6, 0.3, 0.4, 0)]
    boxes("fence", fence, [M["wood"]])
    poles = []
    for x in range(-84, 150, 22):
        poles.append((x - 0.13, x + 0.13, -6.6, -6.34, 0, 10.5, 0))
        poles.append((x - 0.08, x + 0.08, -7.6, -5.3, 9.6, 9.75, 0))
    boxes("poles", poles, [M["wood_dark"]])
    for i in range(26):
        x = RNG.uniform(-80, 140)
        y = RNG.choice((-5.6, 5.6))
        K.prim("S", (RNG.uniform(0.8, 1.8), 0.5, RNG.uniform(0.25, 0.45)), (x, y, 0.05), m=M["snow"], name="snowpile", verts=14)
    # ---- props (Poly Haven CC0 models)
    for i, x in enumerate(range(-78, 150, 24)):
        K.put("street_lamp_01", (x + 5, -6.5, 0.15), rotz=90, height=4.4)
        K.put("street_lamp_01", (x - 6, 6.5, 0.15), rotz=-90, height=4.4)
    for p, aid, rz, hh in (((-26, -7.2), "wooden_barrels_01", 10, 1.1), ((33, 7.1), "wooden_barrels_01", 80, 1.1),
                           ((-36, 6.9), "wooden_crate_02", 15, 0.8), ((47, -7.1), "wooden_crate_01", 40, 0.7),
                           ((-12, -7.3), "fire_hydrant", 0, 0.8), ((61, 6.9), "fire_hydrant", 0, 0.8), ((20, 7.0), "hand_truck", 120, 1.2),
                           ((70, -7.2), "wooden_bucket_01", 0, 0.35), ((-44, -7.2), "cement_bag", 30, 0.3), ((12, 9.8), "wooden_ladder", 0, 3.2),
                           ((-8, 12.0), "wine_barrel_01", 0, 1.0), ((9, 12.5), "wine_barrel_01", 30, 1.0), ((-12, 10.5), "wooden_crate_01", 15, 0.8),
                           ((88, 7.0), "wooden_barrels_01", 200, 1.1), ((102, -7.0), "wooden_crate_02", 75, 0.8)):
        K.put(aid, (p[0], p[1], 0.15 if abs(p[1]) < 8.4 else 0.02), rotz=rz, height=hh)
    # ---- harbour masts beyond the yard
    for i in range(7):
        x = -60 + i * 26 + RNG.uniform(-5, 5)
        y = RNG.uniform(62, 90)
        K.box(x - 9, x + 9, y - 2.2, y + 2.2, -0.5, 2.5, M["hull"], name="ship", bevel=0.1)
        K.prim("C", (0.25, 0.25, 12), (x, y, 13), m=M["wood_dark"], name="mast", verts=8)
        K.prim("C", (0.12, 0.12, 4.5), (x, y, 19), (0, rad(90), rad(RNG.uniform(-20, 20))), m=M["wood_dark"], name="yard_arm", verts=6)
    # ---- shop signs (fictional; our channel name in-world)
    for txt, x, side in (("DUSH FABLE FREIGHT", -30, -1), ("NORTH END COAL CO.", 30, 1), ("HARBOR ROPE & SAIL", 52, -1), ("BAKERY", -52, 1),
                         ("SHIP CHANDLER", 76, -1)):
        f = 8.0 * side
        bd = K.box(x - len(txt) * 0.2 - 0.3, x + len(txt) * 0.2 + 0.3, f - 0.12 * side - 0.06, f - 0.12 * side + 0.06, 3.35, 4.05, M["sign"], name="signboard", bevel=0.02)
        del bd
        K.text3d(txt, 0.42, M["paper"], (x, f - 0.2 * side, 3.7), (rad(90), 0, rad(180 if side < 0 else 0)), extrude=0.01).data.align_y = "CENTER"
    # ---- two 1919 delivery trucks
    trucks = []
    for x, y, rz, col in ((-9, -4.0, 0, M["truck_r"]), (-30, 4.0, 180, M["truck_g"])):
        root = K.empty("truck", (x, y, 0), rot=(0, 0, rad(rz)))
        trucks.append(root)
        K.box(-2.6, 1.2, -1.0, 1.0, 0.7, 2.6, col, parent=root, bevel=0.05, name="cargo")
        K.box(1.2, 2.4, -0.95, 0.95, 0.7, 2.2, col, parent=root, bevel=0.05, name="cab")
        K.box(2.4, 3.6, -0.6, 0.6, 0.7, 1.4, M["el"], parent=root, bevel=0.05, name="hood")
        K.box(-2.7, 3.7, -1.05, 1.05, 0.5, 0.7, M["wood_dark"], parent=root, bevel=0.02, name="chassis")
        for wx in (-1.8, 2.9):
            for wy in (-1.0, 1.0):
                K.prim("C", (0.5, 0.5, 0.1), (wx, wy, 0.5), (rad(90), 0, 0), m=M["tire"], parent=root, name="wheel", verts=20)
    # ---- grocer display around the molasses barrel (slow / lie shots)
    barrel = lathe("barrel", [(0.3, 0.0), (0.34, 0.15), (0.37, 0.5), (0.34, 0.85), (0.3, 1.0)], M["barrel"], J - Vector((0.05, 0.1, 1.0)))
    for z in (0.08, 0.3, 0.7, 0.92):
        K.prim("T", (0.34 + 0.03 * math.sin(math.pi * z), 0.012), barrel.location + Vector((0, 0, z)), m=M["iron"], name="hoop")
    for dx, dy in ((0.9, 0.0), (-0.85, 0.1), (1.65, 0.05)):
        K.put("wooden_crate_01", J + Vector((dx, dy, -1.0)), rotz=RNG.uniform(0, 40), height=0.55)
        for k in range(14):
            K.prim("S", (0.045, 0.045, 0.045), J + Vector((dx + RNG.uniform(-0.2, 0.2), dy + RNG.uniform(-0.15, 0.15), -0.42 + RNG.uniform(0, 0.05))),
                   m=M["apple"], name="apple", verts=10)
    jar = lathe("jar", [(0.0, 0.0), (0.06, 0.0), (0.065, 0.02), (0.065, 0.13), (0.05, 0.15), (0.05, 0.17)], M["glass"], J + Vector((0.05, 0.1, 0.0)), cap=False)
    fill = lathe("jar_fill", [(0.0, 0.004), (0.06, 0.004), (0.061, 0.1), (0.0, 0.1)], M["molasses"], jar.location)
    del fill
    spoon = K.empty("spoon", jar.location + Vector((0.0, 0.0, 0.3)), rot=(rad(-25), 0, 0))
    K.prim("C", (0.008, 0.008, 0.13), (0, 0.12, 0.08), (rad(-60), 0, 0), m=M["wood"], parent=spoon, name="handle", verts=10)
    bowl = K.prim("S", (0.03, 0.04, 0.012), (0, 0.0, 0.0), m=M["wood"], parent=spoon, name="bowl", verts=16)
    K.prim("S", (0.026, 0.034, 0.008), (0, 0.0, 0.006), m=M["molasses"], parent=spoon, name="bowl_fill", verts=16)
    del bowl
    drip = K.empty("drip", jar.location + Vector((0.0, -0.035, 0.27)))
    bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.004, radius2=0.011, depth=1.0, location=(0, 0, -0.5))
    strand = bpy.context.object
    strand.data.materials.append(M["molasses"])
    strand.parent = drip
    drop = K.prim("S", (0.012, 0.012, 0.016), (0, 0, -1.0), m=M["molasses"], parent=drip, name="drop", verts=14)
    snail = K.empty("snail", J + Vector((-0.22, 0.04, 0.0)), rot=(0, 0, rad(10)))
    K.prim("S", (0.055, 0.015, 0.012), (0, 0, 0.012), m=M["snail_body"], parent=snail, name="snail_body", verts=16)
    K.prim("S", (0.024, 0.016, 0.026), (-0.012, 0, 0.036), m=M["shell"], parent=snail, name="shell", verts=20)
    K.prim("T", (0.014, 0.005), (-0.012, -0.012, 0.036), (rad(90), 0, 0), m=M["shell2"], parent=snail, name="spiral")
    for s in (-1, 1):
        K.prim("C", (0.0015, 0.0015, 0.012), (0.05, 0.005 * s, 0.03), (0, rad(-30), 0), m=M["snail_body"], parent=snail, name="stalk", verts=6)
        K.prim("S", (0.003, 0.003, 0.003), (0.056, 0.005 * s, 0.041), m=M["ink"], parent=snail, name="eye", verts=8)
    return {"drip": drip, "strand": strand, "drop": drop, "snail": snail, "barrel": barrel, "trucks": trucks}


def tank(M):
    body = arc("tank_body", TR, -72, 252, 0, TH, M["tank"], T, segs=96)
    pL = arc("panel_L", TR, -108, -90, 0, TH, M["tank"], T, segs=10, origin=T + Vector((TR * math.cos(rad(-108)), TR * math.sin(rad(-108)), 0)))
    pR = arc("panel_R", TR, -90, -72, 0, TH, M["tank"], T, segs=10, origin=T + Vector((TR * math.cos(rad(-72)), TR * math.sin(rad(-72)), 0)))
    bpy.ops.mesh.primitive_cone_add(vertices=96, radius1=TR + 0.2, radius2=0.9, depth=1.8, location=T + Vector((0, 0, TH + 0.9)))
    roof = bpy.context.object
    roof.data.materials.append(M["tank"])
    K.prim("C", (13.55, 13.55, 6.8), T + Vector((0, 0, 6.8)), m=M["molasses"], name="tank_fill", verts=64)
    pts = []
    for z in (0.4, 2.9, 5.4, 7.9, 10.4, 12.9, 15.0):
        n = int(2 * math.pi * TR / 0.34)
        for i in range(n):
            a = 2 * math.pi * i / n
            if rad(-108) < (a if a < math.pi else a - 2 * math.pi) < rad(-72):
                continue
            pts.append(T + Vector(((TR + 0.04) * math.cos(a), (TR + 0.04) * math.sin(a), z)))
    for k in range(24):
        a = rad(-72 + 13.5 * k)
        for i in range(40):
            pts.append(T + Vector(((TR + 0.04) * math.cos(a), (TR + 0.04) * math.sin(a), 0.2 + i * 0.37)))
    rivets("tank_rivets", pts, M["iron"])
    for p, a0, a1, s in ((pL, -108, -90, 1), (pR, -90, -72, -1)):
        pp = []
        for z in (0.4, 2.9, 5.4, 7.9, 10.4, 12.9, 15.0):
            for i in range(13):
                a = rad(a0 + (a1 - a0) * (i + 0.5) / 13)
                pp.append(T + Vector(((TR + 0.04) * math.cos(a), (TR + 0.04) * math.sin(a), z)) - p.location)
        rv = rivets("panel_rivets", pp, M["iron"])
        rv.parent = p
    # ladder up the tank side
    ld = []
    a = rad(-40)
    base = T + Vector(((TR + 0.35) * math.cos(a), (TR + 0.35) * math.sin(a), 0))
    for dz in range(0, 46):
        ld.append((base.x - 0.25, base.x + 0.25, base.y - 0.03, base.y + 0.03, dz * 0.34, dz * 0.34 + 0.04, 0))
    for s in (-0.25, 0.25):
        ld.append((base.x + s - 0.03, base.x + s + 0.03, base.y - 0.04, base.y + 0.04, 0, TH + 0.6, 0))
    boxes("tank_ladder", ld, [M["iron"]])
    return {"body": body, "L": pL, "R": pR, "roof": roof}


def xray_set(M, W4):
    K.prim("C", (60, 60, 0.05), XR + Vector((0, 0, -0.05)), m=M["studio_floor"], name="xr_floor", verts=64)
    grid = []
    for i in range(-10, 11):
        grid.append((XR.x + i * 4 - 0.05, XR.x + i * 4 + 0.05, -40, 40, 0.0, 0.02, 0))
        grid.append((XR.x - 40, XR.x + 40, i * 4 - 0.05, i * 4 + 0.05, 0.0, 0.02, 0))
    boxes("xr_grid", grid, [M["cyan_dim"]])
    shell = K.prim("C", (TR, TR, TH / 2), XR + Vector((0, 0, TH / 2)), m=M["ghost"], name="xr_shell", verts=96)
    del shell
    for z in (0.05, TH):
        K.prim("T", (TR, 0.09), XR + Vector((0, 0, z)), m=M["cyan"], name="xr_ring")
    fill = K.prim("C", (TR - 0.2, TR - 0.2, 0.5), Vector((0, 0, 0.5)), m=M["molasses"], name="xr_fill", verts=96)
    fe = K.empty("xr_fill_root", XR)
    fill.parent = fe
    bar = K.empty("dim50", XR + Vector((-TR - 2.2, -4, 0)))
    K.prim("B", (0.09, 0.09, TH / 2), (0, 0, TH / 2), m=M["cyan"], parent=bar, name="dimbar")
    for z, r in ((TH, 0), (0.0, 180)):
        K.poly("dimhead", [(0, 0.7), (-0.45, 0), (0.45, 0)], 0.1, M["cyan"], loc=(0, 0.05, z), rot=(rad(90), rad(r), 0), parent=bar)
    K.text3d("50 FT", 1.6, M["cyan"], (-1.5, 0, TH * 0.55), (rad(90), 0, rad(-20)), parent=bar, extrude=0.05)
    bar2 = K.empty("dim90", XR + Vector((0, -TR - 3.0, 0.3)))
    K.prim("B", (TR, 0.09, 0.09), (0, 0, 0), m=M["cyan"], parent=bar2, name="dimbar2")
    for x, r in ((TR, -90), (-TR, 90)):
        K.poly("dimhead", [(0, 0.7), (-0.45, 0), (0.45, 0)], 0.1, M["cyan"], loc=(x, 0, 0), rot=(rad(90), 0, rad(r)), parent=bar2)
    K.text3d("90 FT", 1.6, M["cyan"], (0, -0.3, 0.6), (rad(90), 0, 0), parent=bar2, extrude=0.05)
    tg = tag("2.3 MILLION\nGALLONS", XR + Vector((0, -TR - 1.0, TH + 4.2)), 0, M, size=1.5)
    sc_fig = place(W4, XR + Vector((5.5, -TR - 1.6, 0.95)), 20, lambda a: (stand(a), arms_down(a)))
    hat(sc_fig, M, "cap")
    return {"fill": fe, "tag": tg, "bar50": bar, "bar90": bar2}


def leak_set(M, AST, DET, t_roll0, t_roll1):
    CL = LK + Vector((0, TR, 0))
    K.box(LK.x - 60, LK.x + 60, LK.y - 40, LK.y + 30, -0.1, 0.0, M["yard"], name="lk_ground", bevel=0)
    arc("lk_wall", TR, -130, -50, 0, TH, M["steel_grey"], CL, segs=64)

    def ap(x, z, off=0.0):
        a = math.asin(max(-0.99, min(0.99, x / TR)))
        p = CL + Vector(((TR + off) * math.sin(a), -(TR + off) * math.cos(a), z))
        return p, math.degrees(a)
    pts = []
    for z in (0.4, 2.9, 5.4, 7.9, 10.4, 12.9):
        for i in range(70):
            x = -9.5 + i * 0.27
            pts.append(ap(x, z, 0.04)[0])
    for k in range(-3, 4):
        for i in range(40):
            pts.append(ap(k * 3.3, 0.2 + i * 0.37, 0.04)[0])
    rivets("lk_rivets", pts, M["iron"])
    streaks, rings = [], []
    for i, x in enumerate((-3.6, -2.3, -0.7, 1.0, 2.5, 4.0)):
        p, a = ap(x, 7.9, 0.06)
        root = K.empty("streak", p, rot=(0, 0, rad(a)))
        ln = RNG.uniform(3.4, 4.6)
        st = K.prim("B", (RNG.uniform(0.06, 0.11), 0.025, ln / 2), (0, 0, -ln / 2), m=M["molasses"], parent=root, name="streak_m")
        st.modifiers.new("sub", "SUBSURF").levels = 1
        K.kscale(root, [(F(S("leaks")[0]) - 2, (1, 1, 0.35)), (F(S("leaks")[0] + 2.0), (1, 1, 1.0))])
        streaks.append(root)
        pr, _ = ap(x, 7.95, 0.12)
        ring = K.prim("T", (0.38, 0.045), pr, (rad(90), 0, rad(a)), m=M["green"], name="leak_ring")
        rings.append((ring, x))
    t1 = tag("LEAKS\nREPORTED", ap(-1.6, 6.9, 0.7)[0], ap(-1.6, 0)[1], M, size=0.3)
    # painter + roller rig on the arc
    rr = K.empty("roller_rig", ap(-5.5, 0, 1.55)[0], rot=(0, 0, rad(ap(-5.5, 0)[1])))
    for t, x in ((t_roll0 - 0.4, -6.0), (t_roll0, -5.5), (t_roll0 + (t_roll1 - t_roll0) * 0.5, 0.0), (t_roll1, 5.5), (t_roll1 + 0.6, 6.2)):
        p, a = ap(x, 0, 1.55)
        rr.location, rr.rotation_euler = p, (0, 0, rad(a))
        rr.keyframe_insert("location", frame=F(t))
        rr.keyframe_insert("rotation_euler", frame=F(t))
    set_interp(rr, "LINEAR")
    K.upd()

    def painter(a):
        stand(a)
        K.aim(a, "head", (0, -0.4, 1))
        for s, x in ((1, "l"), (-1, "r")):
            K.aim(a, f"upperarm_{x}", (0.12 * s, -0.55, 0.7))
            K.aim(a, f"lowerarm_{x}", (-0.04 * s, -0.3, 1))
    bpy.context.scene.frame_set(1)
    pa = place(DET, rr.location + Vector((0, 0, 0.95)), math.degrees(rr.rotation_euler.z) + 180, painter)
    hat(pa, M, "cap")
    mw = pa.matrix_world.copy()
    pa.parent = rr
    pa.matrix_parent_inverse = rr.matrix_world.inverted()
    pa.matrix_world = mw
    pole = K.prim("C", (0.022, 0.022, 2.4), (0, 0.9, 3.9), (rad(-14), 0, 0), m=M["wood"], parent=rr, name="roller_pole", verts=8)
    head = K.prim("C", (0.085, 0.085, 0.36), (0, 1.44, 6.2), (0, rad(90), 0), m=M["paint_wet"], parent=rr, name="roller", verts=16)
    del pole, head
    strips = []
    for i in range(14):
        x = -5.5 + 11.0 * (i + 0.5) / 14
        p, a = ap(x, 6.25, 0.12)
        s = K.prim("B", (11.0 / 14 / 2 + 0.03, 0.012, 2.65), p, (0, 0, rad(a)), m=M["tank"], name="paint_strip")
        tp = t_roll0 + (t_roll1 - t_roll0) * (i + 0.5) / 14
        K.kscale(s, [(1, (0.0, 1, 1)), (F(tp) - 1, (0.0, 1, 1)), (F(tp) + 2, (1.0, 1, 1))])
        strips.append(s)
    for ring, x in rings:
        tp = t_roll0 + (t_roll1 - t_roll0) * (x + 5.5) / 11.0
        K.show(ring, [(S("leaks")[0] + 0.7, tp + 0.05)])
    t2 = tag("HIDDEN", ap(3.1, 7.0, 0.7)[0], ap(3.1, 0)[1], M, size=0.42, ink=M["red_ink"])

    def pointing(a):
        stand(a)
        K.aim(a, "head", (0.1, -0.35, 1))
        K.aim(a, "upperarm_r", (-0.22, -0.5, 0.85))
        K.aim(a, "lowerarm_r", (-0.2, -0.45, 0.9))
        K.aim(a, "hand_r", (-0.2, -0.45, 0.9))
        K.aim(a, "upperarm_l", (0.14, 0.02, -1))
        K.aim(a, "lowerarm_l", (0.08, -0.18, -1))
    p, a = ap(-4.6, 0, 2.3)
    wa = place(AST, p + Vector((0, 0, 0.95)), a + 165, pointing)
    hat(wa, M, "cap")
    for x in (-7.5, 6.8):
        K.put("wooden_barrels_01", ap(x, 0, 1.2)[0], rotz=RNG.uniform(0, 90), height=1.1)
    for x in (-2.0, 1.6, 3.4):
        K.prim("C", (RNG.uniform(0.4, 0.8), RNG.uniform(0.3, 0.5), 0.01), ap(x, 0.02, 0.5)[0], m=M["molasses"], name="puddle", verts=20)
    K.light("AREA", LK + Vector((-6, -12, 9)), 1500, (1.0, 0.92, 0.8), size=6, name="lk_key", target=LK + Vector((0, 0, 5)))
    return {"tag1": t1, "tag2": t2, "streaks": streaks}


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
    sc.view_settings.exposure = -0.45
    wo = world(sc)
    K.G["font"] = K.font()
    sc.render.film_transparent = False
    sc.cycles.transparent_max_bounces = 32

    def phm(aid, sc_, tint, col):
        try:
            return K.phmat(aid, sc_, tint=tint)
        except Exception as e:
            print("WARN phmat", aid, str(e)[:80])
            return K.mat(aid, col, 0.6)

    noise = K.empty("molasses_flow", (0, 0, 0))
    for f, p in ((1, (0, 0, 0)), (F(D), (D * 2.6, 0, D * 0.8))):
        noise.location = p
        noise.keyframe_insert("location", frame=f)
    set_interp(noise, "LINEAR")
    M = {"cobble": phm("cobblestone_floor_04", 3.0, (0.85, 0.85, 0.9), (0.3, 0.3, 0.32)),
         "walk": phm("concrete_floor_02", 3.0, (0.9, 0.9, 0.95), (0.5, 0.5, 0.52)),
         "yard": phm("snow_02", 4.0, (0.95, 0.97, 1.0), (0.85, 0.88, 0.92)),
         "brickA": phm("brick_wall_001", 2.5, (1.0, 0.8, 0.7), (0.45, 0.18, 0.12)),
         "brickB": phm("brick_wall_003", 2.5, (0.95, 0.75, 0.6), (0.5, 0.25, 0.15)),
         "brickC": phm("painted_worn_brick", 2.5, (0.9, 0.85, 0.75), (0.6, 0.5, 0.4)),
         "tank": paint_mat("tank_paint", (0.3, 0.13, 0.05), (0.52, 0.27, 0.12)),
         "steel_grey": paint_mat("steel_grey", (0.42, 0.45, 0.48), (0.62, 0.65, 0.68)),
         "barrel": phm("brown_planks_05", 1.0, (1.0, 0.85, 0.7), (0.35, 0.2, 0.1)),
         "glass": K.mat("jar_glass", (0.8, 0.9, 0.95), 0.05, trans=0.9), "trim": K.mat("trim", (0.78, 0.72, 0.6), 0.6),
         "door": K.mat("door", (0.1, 0.18, 0.12), 0.5), "lit": K.emis("lit_win", (1.0, 0.72, 0.4), 3.0),
         "snow": K.mat("snow", (0.92, 0.94, 0.98), 0.75), "awning": stripes_mat("awning", (0.75, 0.06, 0.05), (0.92, 0.9, 0.85)),
         "awning2": stripes_mat("awning2", (0.05, 0.3, 0.35), (0.92, 0.9, 0.85)), "el": K.mat("el_steel", (0.06, 0.13, 0.1), 0.5, metal=0.5),
         "tie": K.mat("tie", (0.12, 0.08, 0.05), 0.8), "wood": K.mat("wood", (0.35, 0.22, 0.12), 0.6),
         "wood_dark": K.mat("wood_dark", (0.12, 0.08, 0.05), 0.6), "iron": K.mat("iron", (0.12, 0.11, 0.1), 0.45, metal=0.8),
         "harbor": K.mat("harbor", (0.02, 0.06, 0.08), 0.08), "hull": K.mat("ship_hull", (0.08, 0.06, 0.05), 0.6),
         "sign": K.mat("sign", (0.06, 0.12, 0.2), 0.5), "paper": K.mat("paper", (0.93, 0.88, 0.74), 0.8),
         "ink": K.mat("ink", (0.05, 0.04, 0.03), 0.6), "red_ink": K.mat("red_ink", (0.75, 0.03, 0.02), 0.6),
         "truck_r": K.mat("truck_r", (0.55, 0.06, 0.04), 0.4, coat=0.5), "truck_g": K.mat("truck_g", (0.05, 0.22, 0.3), 0.4, coat=0.5),
         "tire": K.mat("tire", (0.03, 0.03, 0.03), 0.7), "apple": K.mat("apple", (0.6, 0.03, 0.02), 0.35, coat=0.4),
         "snail_body": K.mat("snail_body", (0.32, 0.3, 0.22), 0.25, coat=0.8), "shell": K.mat("shell", (0.55, 0.3, 0.1), 0.35, coat=0.5),
         "shell2": K.mat("shell2", (0.2, 0.08, 0.03), 0.4), "felt": K.mat("felt", (0.03, 0.03, 0.035), 0.8),
         "cap": K.mat("cap", (0.25, 0.22, 0.18), 0.9), "cyan": K.emis("cyan", (0.2, 0.9, 1.0), 6.0),
         "cyan_dim": K.emis("cyan_dim", (0.2, 0.9, 1.0), 1.5), "green": K.emis("green", (0.2, 1.0, 0.3), 9.0),
         "red": K.emis("redx", (1.0, 0.08, 0.05), 9.0), "amber": K.emis("amber", (1.0, 0.6, 0.1), 5.0),
         "ghost": K.fx("ghost", (0.3, 0.85, 1.0), 2.5, "ghost", blend=0.3), "studio_floor": K.mat("studio_floor", (0.72, 0.84, 0.92), 0.6),
         "paint_wet": K.mat("paint_wet", (0.3, 0.15, 0.07), 0.25), "frost": K.mat("frost", (0.85, 0.92, 1.0), 0.3, coat=0.8),
         "snowflake": K.emis("snowflake", (0.9, 0.95, 1.0), 1.5), "glass_t": K.mat("glass_t", (0.8, 0.9, 0.95), 0.05, trans=0.9),
         "thermo_red": K.emis("thermo_red", (1.0, 0.1, 0.05), 6.0), "sundisc": K.emis("sundisc", (1.0, 0.55, 0.2), 30.0)}
    M["molasses"] = molasses_mat(noise)
    M["win"] = K.mat("glass_win", (0.08, 0.12, 0.16), 0.05, metal=0.2)

    # ---- lights: low winter noon sun from the south-east; sunset sun for the toll
    sun = K.link(bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")))
    sun.data.energy, sun.data.angle, sun.data.color = 4.2, rad(1.5), (1.0, 0.95, 0.88)
    sun.rotation_euler = (rad(45), 0, rad(24))
    sun2 = K.link(bpy.data.objects.new("sunset", bpy.data.lights.new("sunset", "SUN")))
    sun2.data.energy, sun2.data.angle, sun2.data.color = 3.2, rad(2), (1.0, 0.5, 0.22)
    sun2.rotation_euler = (rad(84), 0, rad(-90))

    st = street_set(M)
    for tr_ in st["trucks"]:
        K.show(tr_, spans("street", "slow", "burst"))
    tk = tank(M)
    # ---- characters
    vic, w1, w2 = K.char("VIC", TAG), K.char("DET", TAG), K.char("VIC", TAG)
    ast, det, w4 = K.char("VIC", TAG), K.char("DET", TAG), K.char("VIC", TAG)
    trapped = [K.char(c, TAG) for c in ("VIC", "DET", "VIC")]
    coats = {"navy": K.mat("coat_navy", (0.035, 0.05, 0.13), 0.85), "brown": K.mat("coat_brown", (0.2, 0.11, 0.05), 0.85),
             "char": K.mat("coat_char", (0.07, 0.07, 0.08), 0.85), "olive": K.mat("coat_olive", (0.13, 0.14, 0.07), 0.85),
             "work": K.mat("coat_work", (0.12, 0.16, 0.24), 0.9)}
    for ch, c in ((w1, "brown"), (w2, "olive"), (ast, "work"), (det, "work"), (w4, "char"), (trapped[0], "brown"), (trapped[1], "navy"),
                  (trapped[2], "olive")):
        dress(ch, coats[c])

    def reader(a):
        stand(a)
        K.aim(a, "head", (0, -0.45, 1))
        for s, x in ((1, "l"), (-1, "r")):
            K.aim(a, f"upperarm_{x}", (0.18 * s, -0.25, -1))
            K.aim(a, f"lowerarm_{x}", (0.06 * s, -1, 0.3))
    va = place(vic, (8.5, 7.1, 1.1), -30, reader)
    hat(va, M, "bowler")
    paper = K.box(-0.28, 0.28, -0.01, 0.01, -0.2, 0.2, M["paper"], bevel=0.002, name="newspaper")
    paper.location = (K.bone_world(va, "hand_l") + K.bone_world(va, "hand_r")) / 2 + Vector((0, -0.06, 0.12))
    paper.rotation_euler = (rad(-20), 0, 0)
    walkers = []
    for ch, p0, rz, ph in ((w1, (-2.0, 7.2, 1.12), 90, 0.0), (w2, (17.0, -7.4, 1.12), -90, 0.4)):
        a = cycle_char(ch, p0, rz, lambda x: walk(x, 0), lambda x: walk(x, 1), 1.1, D, ph)
        hat(a, M, "bowler" if ch is w1 else "cap")
        d = Vector((1.3 if rz == 90 else -1.3, 0, 0))
        l0 = a.location.copy()
        a.location = l0
        a.keyframe_insert("location", frame=1)
        a.location = l0 + d * D
        a.keyframe_insert("location", frame=F(D))
        set_interp(a, "LINEAR", "location")
        walkers.append(a)
    for a in [va] + walkers:
        K.show(a, spans("street", "slow"))
    K.show(paper, spans("street", "slow"))

    tr_pos = [((52.0, -2.0), -100), ((56.5, -0.2), -60), ((60.0, -3.4), -130)]
    red_hull = K.fx("victim_glow", (1.0, 0.1, 0.06), 10.0, "hull")
    for i, (ch, (p, rz)) in enumerate(zip(trapped, tr_pos)):
        a = cycle_char(ch, (p[0], p[1], 0.95), rz, lambda x: (stand(x), struggle(x, 0)), lambda x: (stand(x), struggle(x, 1)), 0.9 + 0.15 * i, D, i * 0.2)
        hat(a, M, "cap" if i % 2 else "bowler")
        K.hull_char(ch["meshes"], red_hull, 0.018)
        K.show(a, spans("freeze"))

    xr = xray_set(M, w4)
    lk = leak_set(M, ast, det, W[48]["t0"], W[55]["t0"] + 0.1)

    # ---- the wave (root moves along the street; noise empty scrolls the surface)
    wroot = K.empty("wave_root", (0, 0, 0))
    wv = wave_mesh("wave", M["molasses"], noise)
    wv.parent = wroot
    crest = []
    for i in range(380):
        y = RNG.uniform(-8.0, 8.0)
        crest.append((RNG.uniform(0.4, 3.2), y, RNG.uniform(6.2, 7.6)))
    spray = ballistic("spray", crest, M["molasses"], period=1.0, r=0.045, seed=3)
    spray.parent = wroot
    for i, (aid, p, hh) in enumerate((("wine_barrel_01", (3.0, -4.8, 2.6), 1.0), ("wooden_crate_01", (2.2, 3.4, 6.6), 0.9),
                                      ("rusted_wheel_rim_01", (3.9, 6.0, 1.4), 1.1))):
        pr = K.put(aid, Vector(p), rotz=RNG.uniform(0, 360), height=hh, anchor="bottom", parent=wroot)
        if pr:
            for ax, sp in ((0, 0.13 + 0.03 * i), (1, -0.09 - 0.02 * i)):
                fc = pr.driver_add("rotation_euler", ax)
                fc.driver.expression = f"frame * {sp:.3f}"
    wfx = K.empty("wave_fx", (0, 0, 0))
    # rides with the wave 6-10 m in front of the hook camera (the old spot sat on the camera path: white frames at 2.5 s)
    mph = K.text3d("35 MPH", 0.9, M["cyan"], (-1.5, -1.0, 8.2), (rad(62), 0, rad(90)), parent=wfx, extrude=0.06)
    mph.data.align_x = "CENTER"
    mph.data.align_y = "CENTER"
    bar = K.empty("dim25", (4.6, 2.6, 0), parent=wfx)
    K.prim("B", (0.07, 0.07, 3.8), (0, 0, 3.8), m=M["cyan"], parent=bar, name="dimbar25")
    for z, r in ((7.6, 0), (0.0, 180)):
        K.poly("dimhead", [(0, 0.55), (-0.35, 0), (0.35, 0)], 0.08, M["cyan"], loc=(0, 0.04, z), rot=(rad(90), rad(r), 0), parent=bar)
    K.text3d("25 FT", 1.3, M["cyan"], (0.5, 0.0, 8.5), (rad(90), 0, rad(77)), parent=bar, extrude=0.05)
    hk, wvs, lp = S("hook"), S("wave"), S("loop")
    segs = [(hk[0], hk[1], 20.0, 20.0 + V * (hk[1] - hk[0])), (wvs[0], wvs[1], 30.0, 30.0 + V * (wvs[1] - wvs[0])),
            (lp[0], lp[1], 20.0 - V * (lp[1] - lp[0]), 20.0)]
    track(wroot, segs)
    track(wfx, segs)
    K.show(wroot, spans("hook", "wave", "loop"))
    K.show(bar, spans("wave"))
    K.show(mph, spans("hook"))
    K.pop(mph, W[8]["t0"], hk[1])

    # ---- burst: seam glow, rivets flying (slow motion), gush
    bs = S("burst")
    t_split = W[35]["t0"]
    seam = K.box(-0.06, 0.06, T.y - TR - 0.08, T.y - TR + 0.02, 0.3, TH - 0.3, M["red"], bevel=0, name="seam_glow")
    K.show(seam, [(bs[0] + 0.2, t_split + 0.25)])
    for p, sgn in ((tk["L"], -1), (tk["R"], 1)):
        p.rotation_euler = (0, 0, 0)
        for f, ang, mode in ((1, 68 * sgn, "CONSTANT"), (F(S("street")[0]), 0.0, "CONSTANT"), (F(t_split), 0.0, "BEZIER"),
                             (F(t_split + 0.6), 64 * sgn, "BEZIER")):
            p.rotation_euler = (0, rad(-6 * abs(ang) / 68 * sgn), rad(ang))
            p.keyframe_insert("rotation_euler", frame=f)
            K.interp_at(p, f, mode)
    for i in range(36):
        z = RNG.uniform(1.0, 14.0)
        r = K.prim("S", (0.06, 0.06, 0.06), (RNG.uniform(-0.1, 0.1), T.y - TR - 0.1, z), m=M["iron"], name="flying_rivet", verts=8)
        r.keyframe_insert("location", frame=F(t_split))
        r.location += Vector((RNG.uniform(-3.5, 3.5), RNG.uniform(-5.5, -2.5), RNG.uniform(-1.5, 1.0)))
        r.keyframe_insert("location", frame=F(bs[1]))
        set_interp(r, "LINEAR", "location")
        K.show(r, [(t_split, bs[1])])
    gush_root = K.empty("gush_root", (0, T.y - TR + 3.0, 0), rot=(0, 0, rad(-90)))
    gush = wave_mesh("gush", M["molasses"], noise, H=10.0, Wd=8.6, back=9.0, ny=24, xs=0.9, wob=0.4)
    gush.parent = gush_root
    for t, y in ((t_split + 0.1, T.y - TR + 5.9), (bs[1], T.y - TR + 3.6)):
        gush_root.location.y = y
        gush_root.keyframe_insert("location", frame=F(t))
    K.show(gush_root, [(t_split + 0.1, bs[1])])
    pa_root = K.empty("pressure", T)
    for i, a in enumerate((-128, -110, -90, -70, -52)):
        ar = arrow(M["cyan"], 4.0, 0.9, parent=pa_root, loc=((TR + 0.6) * math.cos(rad(a)), (TR + 0.6) * math.sin(rad(a)), 6.0 + (i % 2) * 3.0),
                   rot=(rad(90), 0, rad(a)))
        K.kscale(ar, [(F(lp[0]) + 2 * i, 0.4), (F(lp[0]) + 2 * i + 6, 1.2), (F(lp[0]) + 2 * i + 12, 0.9), (F(lp[0]) + 2 * i + 18, 1.25)])
    K.show(pa_root, spans("loop"))

    # ---- flood, frost, snow, thermometer (freeze + toll)
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=220, y_subdivisions=24, size=1.0)
    flood = bpy.context.object
    flood.name = "flood"
    flood.scale = (170, 16.2, 1)
    bpy.ops.object.transform_apply(scale=True)
    flood.location = (60, 0, 1.08)
    flood.data.materials.append(M["molasses"])
    tx = bpy.data.textures.new("flood_n", "CLOUDS")
    tx.noise_scale = 2.0
    d = flood.modifiers.new("dis", "DISPLACE")
    d.texture, d.strength = tx, 0.12
    for p in flood.data.polygons:
        p.use_smooth = True
    yardf = K.box(-17, 17, 7.9, T.y - TR + 0.5, 0.9, 1.05, M["molasses"], bevel=0, name="flood_yard")
    K.show(flood, spans("freeze", "toll"))
    K.show(yardf, spans("freeze", "toll"))
    fr = appear("frost", [(RNG.uniform(42, 66), RNG.uniform(-7.5, 7.5), 1.16) for _ in range(2600)], M["frost"], S("freeze")[0] + 0.3, 2.4, r=0.035, seed=5)
    K.show(fr, spans("freeze", "toll"))
    sn = snow_gn("snowfall", (38, -8, 0), (68, 8, 15), 7000, M["snowflake"], speed=1.4, wind=0.6, stretch=2.5, size=0.02)
    K.show(sn, spans("freeze"))
    th = K.empty("thermo", (58.0, 7.82, 2.6))
    K.prim("C", (0.09, 0.09, 1.0), (0, 0, 1.0), (0, 0, 0), m=M["glass_t"], parent=th, name="tube", verts=16)
    K.prim("S", (0.17, 0.17, 0.17), (0, 0, 0), m=M["thermo_red"], parent=th, name="bulb", verts=16)
    col = K.prim("C", (0.05, 0.05, 0.5), (0, 0, 0.5), m=M["thermo_red"], parent=th, name="column", verts=12)
    K.box(-0.35, 0.35, 0.02, 0.06, -0.3, 2.2, M["trim"], parent=th, bevel=0.01, name="board")
    fz = S("freeze")
    K.kscale(col, [(F(fz[0]), (1, 1, 1.4)), (F(fz[1]), (1, 1, 0.25))])
    K.show(th, spans("freeze"))
    m_r = M["molasses"].node_tree
    key_val(m_r, "ROUGH", [(1, 0.16), (F(fz[0]), 0.16), (F(fz[0] + 2.6), 0.45), (F(lp[0]) - 1, 0.45), (F(lp[0]), 0.16)], "LINEAR")

    # ---- toll: sunset, pins, outline, tags
    tl_ = S("toll")
    key_val(wo.node_tree, "SUNSET", [(1, 0.0), (F(tl_[0]), 1.0), (F(tl_[1]), 0.0)], "CONSTANT")
    K.hide_during(sun, [tl_])
    K.show(sun2, [tl_])
    disc = K.prim("S", (6, 6, 6), (-200, -3, 14), m=M["sundisc"], name="sun_disc", verts=24)
    K.show(disc, [tl_])
    pins = []
    used = []
    while len(pins) < 21:
        p = Vector((RNG.uniform(-12, 76), RNG.uniform(-6.5, 0.8), 0))
        if any((p - q).length < 4.0 for q in used):
            continue
        used.append(p)
        root = K.empty("pin", p + Vector((0, 0, 1.1)))
        K.prim("S", (0.95, 0.95, 0.95), (0, 0, 2.4), m=M["red"], parent=root, name="pin_head", verts=16)
        bpy.ops.mesh.primitive_cone_add(vertices=12, radius1=0.45, radius2=0.0, depth=2.0, location=(0, 0, 1.0), rotation=(rad(180), 0, 0))
        c = bpy.context.object
        c.parent = root
        c.data.materials.append(M["red"])
        tp = W[79]["t0"] + 1.1 * len(pins) / 21
        K.pop(root, tp)
        K.show(root, [tl_])
        pins.append(root)
    for i in range(150):
        p = Vector((RNG.uniform(-14, 80), RNG.uniform(-7.5, 1.0), 1.15)) if i % 6 else Vector((RNG.uniform(-15, 15), RNG.uniform(8.6, 10.0), 1.15))
        dsc = K.prim("C", (0.42, 0.42, 0.04), p, m=M["amber"], name="hurt_dot", verts=10)
        K.pop(dsc, W[85]["t0"] + 1.0 * i / 150)
        K.show(dsc, [tl_])
    ol = []
    for (x0, y0), (x1, y1) in zip([(-17, 7.9), (-17, T.y - TR), (17, T.y - TR), (17, 7.9), (140, 7.9), (140, -7.9), (-21, -7.9), (-21, 7.9)],
                                  [(-17, T.y - TR), (17, T.y - TR), (17, 7.9), (140, 7.9), (140, -7.9), (-21, -7.9), (-21, 7.9), (-17, 7.9)]):
        ol.append((min(x0, x1) - 0.3, max(x0, x1) + 0.3, min(y0, y1) - 0.3, max(y0, y1) + 0.3, 1.2, 1.5, 0))
    olo = boxes("flood_outline", ol, [M["cyan"]])
    K.show(olo, [tl_])
    for body, at, w_ in (("21 DIED", (24.0, -2.0, 9.0), 2.4), ("ABOUT 150\nHURT", (47.0, 2.5, 9.0), 1.9)):
        tg = tag(body, Vector(at), 0, M, size=w_)
        tg.rotation_euler = (rad(-90), 0, rad(90))
        K.pop(tg, W[79]["t0"] + 0.2 if body.startswith("21") else W[85]["t0"] + 0.2)
        K.show(tg, [tl_])

    # ---- street-shot extras: date tag, rewind icon; slow/lie tags; drip + snail
    stt = S("street")
    dt = tag("COMMERCIAL ST.\nJAN 15, 1919", Vector((11.0, -4.6, 2.6)), 90, M, size=0.12)
    K.pop(dt, stt[0] + 0.5, stt[1])
    rw = rewind_icon(M["cyan"], Vector((10.5, -0.8, 3.1)), 90, s=0.3)
    K.pop(rw, stt[0] + 0.05, stt[0] + 1.3)
    sl = S("slow")
    slt = tag("SLOWEST THING\nON EARTH?", J + Vector((0.17, 0.16, 0.12)), 0, M, size=0.012)
    K.pop(slt, W[25]["t0"] - 0.1, sl[1])
    lie = S("lie")
    lab = tag("SLOW AS\nMOLASSES", J + Vector((-0.06, -0.47, -0.45)), 0, M, size=0.045)
    xm = K.poly("redX", K.x_pts(0.3, w=0.07), 0.006, M["red"], loc=J + Vector((-0.06, -0.5, -0.45)), rot=(rad(90), 0, 0))
    K.pop(xm, W[93]["t0"], lie[1])
    K.show(lab, [lie])
    dr = st["drip"]
    K.kscale(dr, [(1, (1, 1, 0.3)), (F(sl[0]), (1, 1, 0.12)), (F(sl[1]), (1, 1, 0.26)), (F(lie[0]), (1, 1, 0.14)), (F(lie[1]), (1, 1, 0.2))])
    sn_ = st["snail"]
    for t, dx in ((1, 0.0), (sl[0], 0.0), (sl[1], 0.05), (lie[0], 0.08), (lie[1], 0.1)):
        sn_.location = J + Vector((-0.22 + dx, 0.04, 0.0))
        sn_.keyframe_insert("location", frame=max(1, F(t) if t != 1 else 1))
    K.show(st["drip"], spans("slow", "lie"))

    K.light("AREA", J + Vector((0.9, 1.3, 0.9)), 35, (1.0, 0.85, 0.65), size=1.2, name="jar_key", target=J + Vector((0, 0, 0.1)))
    K.light("AREA", J + Vector((-0.6, -0.5, 0.6)), 10, (0.7, 0.8, 1.0), size=0.8, name="jar_fill", target=J + Vector((0, 0, 0.1)))
    K.light("SPOT", J + Vector((-0.2, 1.2, 0.5)), 60, (1.0, 0.6, 0.25), size=0.05, name="jar_rim", target=J + Vector((0, 0, 0.12)), spot=40)
    # ---- extra fill light for the street fronts (sky bounce) and the tank
    K.light("AREA", T + Vector((0, -40, 20)), 6000, (0.85, 0.92, 1.0), size=(30, 10), name="tank_fill", target=T + Vector((0, 0, 7)))

    # ---------------------------------------------------------------- cameras
    a, b = hk  # HOOK: race ahead of the wave, rise over the crest, high reveal
    K.cam_shot("hook", a, b, [(0.0, Vector((34, -2.5, 2.2)), Vector((18, 0, 4.2))),
                              (0.29, Vector((34 + V * 1.2, -1.6, 2.6)), Vector((18 + V * 1.2, 0, 4.6))),
                              (0.48, Vector((58.0, -2.8, 7.0)), Vector((51.5, -1.5, 7.2))),
                              (0.69, Vector((70, -3.0, 12.0)), Vector((60, 0, 5.0))),
                              (1.0, Vector((96, -4.0, 20.0)), Vector((70, 0, 2.0)))],
                lens=[(0.0, 22), (0.3, 22), (0.46, 40), (0.62, 28), (1.0, 22)], fstop=4.0,
                focus=[(0.0, Vector((22, 0, 5))), (0.29, Vector((41, 0, 5.5))), (0.48, Vector((53.2, -1.5, 7.2))), (0.75, Vector((65, 0, 4)))],
                noise=1.2)
    a, b = stt  # POV: you're standing on Commercial Street, pan from the street to the giant tank
    K.cam_shot("street", a, b, [(0.0, Vector((16.5, -2.6, 1.66)), Vector((-12, -1.0, 2.6))),
                                (0.35, Vector((15.8, -2.4, 1.62)), Vector((-8, 5, 3.2))),
                                (1.0, Vector((14.4, -1.9, 1.68)), Vector((1, 22, 9.5)))], lens=(22, 20), fstop=5.6,
               focus=[(0.0, Vector((11.0, -4.6, 2.6))), (0.4, Vector((8.5, 7.1, 1.6))), (0.8, T + Vector((0, -TR, 6)))], whip_in=-70, noise=1.3)
    a, b = sl  # macro orbit: drip -> snail, the tank across the street
    jl = J + Vector((0.05, 0.1, 0.0))
    K.cam_shot("slow", a, b, [(0.0, jl + Vector((-0.5, -0.72, 0.24)), jl + Vector((0, -0.03, 0.2))),
                              (1.0, jl + Vector((0.42, -0.66, 0.12)), jl + Vector((-0.24, -0.03, 0.04)))], lens=(65, 85), fstop=2.2,
               focus=[(0.0, jl + Vector((0, -0.035, 0.18))), (0.55, jl + Vector((0, -0.035, 0.15))), (0.75, J + Vector((-0.2, 0.04, 0.03)))],
               whip_in=75, noise=0.6)
    a, b = bs  # low-angle hero on the seam, crash zoom + shake on "splits"
    u_s = (t_split - a) / (b - a)
    K.cam_shot("burst", a, b, [(0.0, Vector((-3.2, -7.0, 0.9)), Vector((0, T.y - TR, 7.5))),
                               (u_s, Vector((-1.4, -6.3, 0.8)), Vector((0, T.y - TR, 8.0))),
                               (1.0, Vector((-0.7, -5.6, 0.8)), Vector((0, T.y - TR, 6.5)))],
               lens=[(0.0, 22), (u_s, 24), (u_s + 0.08, 42), (1.0, 36)], fstop=4.0, focus=Vector((0, T.y - TR, 6.0)), shake=(t_split,), whip_in=-80)
    a, b = S("gallons")  # fast orbit round the x-ray tank
    C = XR + Vector((0, 0, 7))
    keys = []
    for u, ang, h in ((0.0, -128, 10), (0.5, -92, 8), (1.0, -56, 6)):
        keys.append((u, C + Vector((46 * math.cos(rad(ang)), 46 * math.sin(rad(ang)), h)), C + Vector((0, 0, 1.5))))
    K.cam_shot("gallons", a, b, keys, lens=(24, 27), fstop=8.0, focus=C, whip_in=80, noise=0.8)
    K.kscale(xr["fill"], [(1, (1, 1, 0.02)), (F(a), (1, 1, 0.02)), (F(a + 0.95), (1, 1, 13.8))])
    K.pop(xr["tag"], W[40]["t0"] - 0.05, b)
    K.pop(xr["bar50"], a + 0.25, b)
    K.pop(xr["bar90"], a + 0.5, b)
    a, b = S("leaks")  # worker points at the leaks, then follow the roller painting them brown
    t0r, t1r = W[48]["t0"], W[55]["t0"] + 0.1
    ur0 = (t0r - a) / (b - a)
    K.cam_shot("leaks", a, b, [(0.0, LK + Vector((-6.6, -5.6, 1.3)), LK + Vector((-3.6, 0, 4.4))),
                               (ur0, LK + Vector((-5.0, -5.6, 2.6)), LK + Vector((-4.0, 0, 5.6))),
                               (1.0, LK + Vector((4.6, -5.3, 4.0)), LK + Vector((3.8, 0.5, 5.6)))], lens=(24, 26), fstop=4.0,
               focus=[(0.0, LK + Vector((-3.4, 0, 6))), (ur0, LK + Vector((-5, 0.9, 6))), (1.0, LK + Vector((4.6, 0.9, 6.2)))], whip_in=70)
    K.pop(lk["tag1"], W[45]["t0"] - 0.05, b)
    K.pop(lk["tag2"], W[54]["t0"], b)
    a, b = wvs  # 3/4 front tracking with the wave, 25 FT bar
    x0 = 30.0
    K.cam_shot("wave", a, b, [(0.0, Vector((x0 + 21, -3.8, 2.2)), Vector((x0 + 2, 0.5, 4.2))),
                              (0.5, Vector((x0 + V * (b - a) * 0.5 + 17, -3.6, 3.0)), Vector((x0 + V * (b - a) * 0.5 + 1, 0, 4.6))),
                              (1.0, Vector((x0 + V * (b - a) + 12, -2.5, 3.8)), Vector((x0 + V * (b - a) - 1.0, 0, 4.4)))],
               lens=(24, 24), fstop=4.0, focus=[(0.0, Vector((x0 + 3, -3, 4))), (1.0, Vector((x0 + V * (b - a) + 2, -3, 4)))], whip_in=-75, noise=1.3)
    a, b = fz  # high angle down to a trapped figure, push in
    K.cam_shot("freeze", a, b, [(0.0, Vector((43, -6.6, 11.5)), Vector((55, 0, 1.0))),
                                (0.5, Vector((47.6, -5.6, 6.0)), Vector((54, -1.0, 1.3))),
                                (1.0, Vector((50.4, -4.7, 2.5)), Vector((52.1, -2.0, 1.6)))], lens=(22, 35), fstop=2.8,
               focus=[(0.0, Vector((55, 0, 1.2))), (0.7, Vector((52.0, -2.0, 1.6)))], whip_in=70, noise=1.0)
    a, b = tl_  # sunset glide, crane up to top-down, rotate: pins + dots
    K.cam_shot("toll", a, b, [(0.0, Vector((78, -2.5, 2.6)), ("E", (86, 0, 90))),
                              (0.3, Vector((54, -1.0, 38)), ("E", (38, 0, 90))),
                              (0.5, Vector((36, 0.0, 70)), ("E", (0, 0, 92))),
                              (1.0, Vector((33, 0.0, 64)), ("E", (0, 0, 116)))], lens=(24, 27), fstop=11, noise=0.5,
               focus=Vector((33, 0, 1)), whip_in=-70)
    a, b = lie  # back to the barrel: crash zoom on the saying, red X
    lb = J + Vector((-0.06, -0.47, -0.45))
    u_l = (W[93]["t0"] - a) / (b - a)
    K.cam_shot("lie", a, b, [(0.0, J + Vector((0.6, -1.35, 0.3)), lb + Vector((0, 0, 0.1))),
                             (u_l, J + Vector((0.25, -1.2, 0.0)), lb),
                             (1.0, J + Vector((0.1, -1.08, -0.3)), lb)],
               lens=[(0.0, 28), (u_l - 0.05, 32), (u_l + 0.1, 52), (1.0, 58)], fstop=2.8, focus=lb, whip_in=80, shake=(W[93]["t0"],))
    a, b = lp  # LOOP: pressure arrows on the burst tank, swing ahead of the wave = frame 0
    K.cam_shot("loop", a, b, [(0.0, Vector((6, 3.5, 5.5)), Vector((0, T.y - TR, 7.0))),
                              (0.45, Vector((15, 1.5, 3.4)), Vector((3, 1.5, 4.5))),
                              (1.0, Vector((34, -2.5, 2.2)), Vector((18, 0, 4.2)))], lens=(22, 22), fstop=4.0,
               focus=[(0.0, Vector((0, T.y - TR, 7))), (0.5, Vector((8, 0, 4))), (1.0, Vector((22, 0, 5)))], whip_in=-70, noise=1.2)

    cap = K.captions_ref(sc, W, D, proj.get("hook_text", "BOSTON'S SYRUP\nTSUNAMI"), ("SYRUP", "TSUNAMI"), 3.0)
    K.compositor(sc, cap)
    print(f"BUILD_OK objects={len(bpy.data.objects)} frames={sc.frame_end} D={D} shots={len(K.G['shots'])}")
