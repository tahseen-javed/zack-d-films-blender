"""CONTENT-20261130-0005 "Not a Tomb" - type D POV history myth-check built to REFERENCE_12 / CLAUDE.md 15.

One location: Black Canyon, 1933, bright desert noon (sky blue + red-orange rock, complementary). You are an inspector.
- the dam as a grid of concrete columns (5 ft lifts as lines), wooden forms, a cableway bucket pouring concrete;
- the rumor: a translucent ghost worker (what might have happened) falls into a wet pour, neon question mark;
- the alternative: ONE giant monolith pour glowing with heat, a 125-year rotation arc, red cracks;
- columns rising block by block ("about 215 blocks"), one lift growing with a 5 FT bar;
- x-ray: cyan cooling pipes with flowing ice water ("582 miles"); a green scanner finds no one; red X on the ghost.
Respectful: the 96 is shown as rows of white hard hats on the crest, no bodies, no gore. Captions 15.4, hook 15.14.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "kit"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import povkit as K  # noqa: E402
import dushkit as H  # noqa: E402
import timeline as tl  # noqa: E402

rad, F = math.radians, K.F
RNG = random.Random(1933)
TAG = "kit-chars-v2"
LIFT = 1.524           # 5 ft
CW = 8.0               # column width (m)
NX, NY = 10, 5         # columns across the canyon (x) and through the dam (y)
PC = (5, 0)            # the column being poured (front row: hook / loop / rumor)
PI = (4, 0)            # the inspector's column
XC = Vector((0.0, 600.0, 0.0))  # x-ray pipe set (one big cutaway column)
G_S = {}


def S(n):
    return G_S[n]


def spans(*names):
    return [S(n) for n in names]


def base_box(x0, x1, y0, y1, h, m, name, bevel=0.05):
    """Box whose origin sits at the centre of its base (so scale-Z grows it from the ground)."""
    o = K.box(x0, x1, y0, y1, 0, h, m, bevel=bevel, name=name)
    o.data.transform(Matrix.Translation(Vector((0, 0, h / 2))))
    o.location.z = 0.0
    return o


def col_xy(i, j):
    return Vector((-NX * CW / 2 + CW * (i + 0.5), -NY * CW / 2 + CW * (j + 0.5), 0.0))


def world(sc):
    w = bpy.data.worlds.new("desert")
    w.use_nodes = True
    nt = w.node_tree
    N, L = nt.nodes, nt.links
    bg = next(n for n in N if n.type == "BACKGROUND")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.0, (0.85, 0.78, 0.66, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.5, (0.05, 0.32, 0.85, 1)
    cr.color_ramp.elements.new(0.12).color = (0.42, 0.68, 0.95, 1)
    L.new(sep.outputs["Z"], cr.inputs["Fac"])
    L.new(cr.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    sc.world = w


def concrete_mat(name, wet=False, heat=False):
    """Pale concrete with darker 5 ft lift lines (world Z) + optional heat glow (value node HEAT)."""
    m, nt, out = H.nmat(name)
    N, L = nt.nodes, nt.links
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(geo.outputs["Position"], sep.inputs[0])
    fr = H.math_node(nt, "FLOORED_MODULO", sep.outputs["Z"], None, vb=LIFT)
    line = H.math_node(nt, "LESS_THAN", fr, None, vb=0.1)
    nz = N.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 0.9
    nz.inputs["Detail"].default_value = 10.0
    L.new(geo.outputs["Position"], nz.inputs["Vector"])
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].color, cr.color_ramp.elements[1].color = (0.27, 0.26, 0.24, 1), (0.52, 0.5, 0.46, 1)
    L.new(nz.outputs["Fac"], cr.inputs["Fac"])
    mix = N.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    L.new(line, mix.inputs["Factor"])
    L.new(cr.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = (0.12, 0.115, 0.11, 1)
    b = N.new("ShaderNodeBsdfPrincipled")
    L.new(mix.outputs[2], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.12 if wet else 0.85
    if wet:
        b.inputs["Coat Weight"].default_value = 0.6
    bp = N.new("ShaderNodeBump")
    bp.inputs["Strength"].default_value = 0.15
    L.new(nz.outputs["Fac"], bp.inputs["Height"])
    L.new(bp.outputs[0], b.inputs["Normal"])
    if heat:
        hv = H.value_node(nt, "HEAT", 0.0)
        hz = N.new("ShaderNodeTexNoise")
        hz.inputs["Scale"].default_value = 0.08
        L.new(geo.outputs["Position"], hz.inputs["Vector"])
        hr = N.new("ShaderNodeValToRGB")
        hr.color_ramp.elements[0].color, hr.color_ramp.elements[1].color = (1.0, 0.1, 0.01, 1), (1.0, 0.38, 0.04, 1)
        L.new(hz.outputs["Fac"], hr.inputs["Fac"])
        L.new(hr.outputs["Color"], b.inputs["Emission Color"])
        # 0.55 (was 1.6): sun + strong emission washed the whole monolith shot out to pale peach (v1 final, 11-15.5 s)
        L.new(H.math_node(nt, "MULTIPLY", hv.outputs[0], None, vb=0.55), b.inputs["Emission Strength"])
    L.new(b.outputs[0], out.inputs[0])
    return m


def flow_mat(name, col=(0.2, 0.9, 1.0), speed=1.5, scale=0.6):
    """Emissive bands that travel along X over time (ice water in the pipes)."""
    m, nt, out = H.nmat(name)
    N, L = nt.nodes, nt.links
    tc = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping")
    L.new(tc.outputs["Object"], mp.inputs["Vector"])
    fc = mp.inputs["Location"].driver_add("default_value", 0)
    fc.driver.expression = f"-frame / {K.G['fps']} * {speed}"
    wv = N.new("ShaderNodeTexWave")
    wv.inputs["Scale"].default_value = scale
    wv.inputs["Distortion"].default_value = 0.0
    L.new(mp.outputs[0], wv.inputs["Vector"])
    b = N.new("ShaderNodeBsdfPrincipled")
    b.inputs["Base Color"].default_value = (0.08, 0.12, 0.15, 1)
    b.inputs["Metallic"].default_value = 0.8
    b.inputs["Roughness"].default_value = 0.3
    b.inputs["Emission Color"].default_value = (*col, 1)
    band = H.math_node(nt, "POWER", wv.outputs["Fac"], None, vb=6.0)
    L.new(H.math_node(nt, "ADD", H.math_node(nt, "MULTIPLY", band, None, vb=5.0), None, vb=0.08), b.inputs["Emission Strength"])
    L.new(b.outputs[0], out.inputs[0])
    return m


def canyon(M):
    for side in (-1, 1):
        bpy.ops.mesh.primitive_grid_add(x_subdivisions=70, y_subdivisions=50, size=1.0)
        g = bpy.context.object
        g.name = "canyon_wall"
        g.scale = (180, 420, 1)
        bpy.ops.object.transform_apply(scale=True)
        g.rotation_euler = (0, rad(-76 * side), 0)
        g.location = (side * (NX * CW / 2 + 22), 0, 60)
        g.data.materials.append(M["rock"])
        tx = bpy.data.textures.new("rock_n%d" % side, "CLOUDS")
        tx.noise_scale, tx.noise_depth = 9.0, 4
        d = g.modifiers.new("dis", "DISPLACE")
        d.texture, d.strength = tx, 7.0
        sb = g.modifiers.new("sub", "SUBSURF")
        sb.levels = sb.render_levels = 1
    K.box(-120, 120, -210, 210, -1.0, 0.0, M["sand"], name="canyon_floor", bevel=0)
    K.box(-60, 60, 26, 400, -0.6, 2.5, M["river"], name="reservoir_low", bevel=0)
    K.box(-60, 60, -400, -26, -0.6, 0.3, M["river"], name="river", bevel=0)
    for k in range(18):  # boulders + scrub on the floor
        p = Vector((RNG.choice((-1, 1)) * RNG.uniform(44, 60), RNG.uniform(-120, 120), 0))
        K.prim("S", (RNG.uniform(1.5, 4), RNG.uniform(1.5, 4), RNG.uniform(1, 2.5)), p, m=M["rock_plain"], name="boulder", verts=12)


def dam(M, heights):
    cols = {}
    for i in range(NX):
        for j in range(NY):
            h = heights[(i, j)]
            c = col_xy(i, j)
            o = base_box(c.x - CW / 2 + 0.15, c.x + CW / 2 - 0.15, c.y - CW / 2 + 0.15, c.y + CW / 2 - 0.15, h, M["concrete"], "column")
            cols[(i, j)] = o
    # forms on the column being poured + catwalk planks
    c = col_xy(*PC)
    h = heights[PC]
    fr = []
    for k in range(10):
        a = -CW / 2 + 0.15 + k * (CW - 0.3) / 9
        fr += [(c.x + a - 0.06, c.x + a + 0.06, c.y - CW / 2 + 0.05, c.y - CW / 2 + 0.15, h - 0.2, h + 1.6, 0),
               (c.x + a - 0.06, c.x + a + 0.06, c.y + CW / 2 - 0.15, c.y + CW / 2 - 0.05, h - 0.2, h + 1.6, 0),
               (c.x - CW / 2 + 0.05, c.x - CW / 2 + 0.15, c.y + a - 0.06, c.y + a + 0.06, h - 0.2, h + 1.6, 0),
               (c.x + CW / 2 - 0.15, c.x + CW / 2 - 0.05, c.y + a - 0.06, c.y + a + 0.06, h - 0.2, h + 1.6, 0)]
    for z in (h + 0.3, h + 1.0, h + 1.5):
        fr += [(c.x - CW / 2, c.x + CW / 2, c.y - CW / 2 - 0.02, c.y - CW / 2 + 0.05, z, z + 0.25, 1),
               (c.x - CW / 2, c.x + CW / 2, c.y + CW / 2 - 0.05, c.y + CW / 2 + 0.02, z, z + 0.25, 1),
               (c.x - CW / 2 - 0.02, c.x - CW / 2 + 0.05, c.y - CW / 2, c.y + CW / 2, z, z + 0.25, 1),
               (c.x + CW / 2 - 0.05, c.x + CW / 2 + 0.02, c.y - CW / 2, c.y + CW / 2, z, z + 0.25, 1)]
    H.boxes("forms", fr, [M["wood"], M["plank"]])
    wet = K.box(c.x - CW / 2 + 0.2, c.x + CW / 2 - 0.2, c.y - CW / 2 + 0.2, c.y + CW / 2 - 0.2, h, h + 0.9, M["wet"], bevel=0.02, name="wet_pour")
    return cols, wet


def cableway(M, bucket_at):
    for y in (-3, 3):
        K.prim("C", (0.08, 0.08, 120), (0, y, 92), (0, rad(90), 0), m=M["steel"], name="cable", verts=8)
    trolley = K.empty("trolley", bucket_at + Vector((0, 0, 30)))
    K.box(-1.5, 1.5, -3.4, 3.4, -0.4, 0.4, M["steel"], parent=trolley, bevel=0.05, name="trolley_frame")
    bucket = K.empty("bucket", bucket_at)
    H.lathe("bucket_body", [(0.5, -1.6), (1.15, -0.9), (1.25, 0.0), (1.25, 1.2), (1.3, 1.35)], M["bucket"], (0, 0, 0)).parent = bucket
    K.prim("T", (1.27, 0.06), (0, 0, 1.3), m=M["steel"], parent=bucket, name="bucket_rim")
    K.prim("C", (0.45, 0.45, 0.25), (0, 0, -1.7), m=M["steel"], parent=bucket, name="bucket_gate", verts=16)
    for dx, dy in ((1.2, 0), (-1.2, 0), (0, 1.2), (0, -1.2)):
        L_ = Vector((0, 0, 30)) - Vector((dx, dy, 1.3))
        cb = K.prim("C", (0.03, 0.03, L_.length / 2), Vector((dx, dy, 1.3)) + L_ / 2, m=M["steel"], parent=bucket, name="hang", verts=6)
        cb.rotation_euler = L_.to_track_quat("Z", "Y").to_euler()
    trolley.parent = bucket
    trolley.location = (0, 0, 30)
    stream = K.prim("C", (0.32, 0.32, 1.0), (0, 0, -1.0), m=M["wet"], parent=None, name="stream", verts=16)
    tx = bpy.data.textures.new("stream_n", "CLOUDS")
    tx.noise_scale = 0.4
    d = stream.modifiers.new("dis", "DISPLACE")
    d.texture, d.strength, d.texture_coords = tx, 0.12, "OBJECT"
    flow = K.empty("stream_flow", (0, 0, 0))
    d.texture_coords_object = flow
    for f, z in ((1, 0.0), (F(40), -120.0)):
        flow.location.z = z
        flow.keyframe_insert("location", frame=f)
    H.set_interp(flow, "LINEAR")
    return bucket, stream


def ghost_worker(ch, M):
    for o in ch["meshes"]:
        o.data.materials.clear()
        o.data.materials.append(M["ghost"])
        for a in ("visible_shadow",):
            setattr(o, a, False)


def qmark(m, at, s=1.0):
    root = K.empty("qmark", at, rot=(rad(90), 0, 0))
    t = K.text3d("?", 2.6 * s, m, (0, 0, 0), (0, 0, 0), parent=root, extrude=0.12 * s)
    t.data.align_y = "CENTER"
    return root


def crack_line(m, start, dirn, n=9, step=1.6, seed=0, w=0.18):
    rr = random.Random(seed)
    p, d = Vector(start), Vector(dirn).normalized()
    out = []
    for k in range(n):
        d = (d + Vector((rr.uniform(-0.5, 0.5), 0, rr.uniform(-0.5, 0.5)))).normalized()
        q = p + d * step * rr.uniform(0.7, 1.2)
        mid, v = (p + q) / 2, q - p
        seg = K.prim("B", (v.length / 2 + w * 0.5, w / 2, w / 2), mid, m=m, name="crack", smooth=False)
        seg.rotation_euler = (0, -math.atan2(v.z, v.x), 0)
        out.append(seg)
        p = q
    return out


def pipes(M, center, size=(14, 14), levels=(2.0, 3.5, 5.0, 6.5, 8.0), step=0.9):
    """Serpentine cooling coils (curve objects) inside the x-ray column."""
    objs = []
    for li, z in enumerate(levels):
        cu = bpy.data.curves.new("coil%d" % li, "CURVE")
        cu.dimensions = "3D"
        cu.bevel_depth, cu.bevel_resolution = 0.06, 3
        sp = cu.splines.new("POLY")
        pts = []
        y = -size[1] / 2
        k = 0
        while y <= size[1] / 2 + 1e-6:
            xa, xb = (-size[0] / 2, size[0] / 2) if k % 2 == 0 else (size[0] / 2, -size[0] / 2)
            pts += [(xa, y, z), (xb, y, z)]
            y += step
            k += 1
        sp.points.add(len(pts) - 1)
        for p, c in zip(sp.points, pts):
            p.co = (center.x + c[0], center.y + c[1], center.z + c[2], 1)
        o = K.link(bpy.data.objects.new("coil%d" % li, cu))
        cu.materials.append(M["pipe_flow"])
        objs.append(o)
    return objs


# ---------------------------------------------------------------- poses
def p_inspect(a):
    H.stand(a)
    K.aim(a, "upperarm_l", (0.2, -0.35, -0.8))
    K.aim(a, "lowerarm_l", (-0.15, -1, 0.35))
    K.aim(a, "upperarm_r", (-0.3, -0.5, 0.2))
    K.aim(a, "lowerarm_r", (-0.35, -0.6, 0.7))
    K.aim(a, "head", (0.2, -0.5, 1))


def p_fall(a):
    H.stand(a)
    H.hands_up(a)
    K.aim(a, "thigh_l", (0.25, -0.3, -1))
    K.aim(a, "thigh_r", (-0.2, 0.3, -1))
    K.aim(a, "calf_r", (-0.1, 0.8, -1))


def p_work(a):
    H.stand(a, lean=-0.25)
    for s, x in ((1, "l"), (-1, "r")):
        K.aim(a, f"upperarm_{x}", (0.18 * s, -0.55, -0.7))
        K.aim(a, f"lowerarm_{x}", (0.05 * s, -0.8, -0.6))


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
    sc.view_settings.exposure = -0.5
    world(sc)
    K.G["font"] = K.font()
    sc.render.film_transparent = False
    sc.cycles.transparent_max_bounces = 32

    def phm(aid, sc_, tint, col):
        try:
            return K.phmat(aid, sc_, tint=tint)
        except Exception as e:
            print("WARN phmat", aid, str(e)[:80])
            return K.mat(aid, col, 0.6)
    M = {"rock": phm("red_sandstone_wall", 12.0, (1.05, 0.72, 0.5), (0.55, 0.28, 0.15)),
         "rock_plain": phm("rock_face", 3.0, (1.0, 0.7, 0.5), (0.5, 0.3, 0.2)),
         "sand": phm("dirt", 6.0, (1.0, 0.82, 0.62), (0.6, 0.45, 0.3)),
         "river": K.mat("river", (0.03, 0.12, 0.14), 0.06), "wood": K.mat("form_wood", (0.45, 0.3, 0.16), 0.7),
         "plank": phm("brown_planks_05", 1.0, (1.1, 0.95, 0.8), (0.4, 0.25, 0.12)), "steel": K.mat("steel", (0.2, 0.2, 0.22), 0.35, metal=0.9),
         "bucket": K.mat("bucket", (0.55, 0.35, 0.08), 0.5, metal=0.6), "paper": K.mat("paper", (0.95, 0.9, 0.78), 0.8),
         "ink": K.mat("ink", (0.05, 0.04, 0.03), 0.6), "ink_red": K.mat("ink_red", (0.7, 0.02, 0.02), 0.5),
         "cyan": K.emis("cyan", (0.2, 0.9, 1.0), 7.0), "red": K.emis("redx", (1.0, 0.1, 0.04), 10.0), "green": K.emis("green", (0.2, 1.0, 0.35), 9.0),
         "ghost": K.fx("ghost", (0.8, 0.97, 1.0), 6.0, "ghost", blend=0.45), "xray": K.fx("xray", (0.25, 0.8, 1.0), 1.0, "ghost", blend=0.2),
         "felt": K.mat("hat_white", (0.9, 0.9, 0.88), 0.4), "cap": K.mat("hat_white", (0.9, 0.9, 0.88), 0.4),
         "shirt": K.mat("shirt_khaki", (0.55, 0.45, 0.28), 0.85), "denim": K.mat("denim", (0.12, 0.2, 0.38), 0.85),
         "helmet": K.mat("helmet", (0.92, 0.92, 0.9), 0.35, coat=0.5), "frost": K.mat("frost", (0.85, 0.93, 1.0), 0.3, coat=0.8)}
    M["concrete"] = concrete_mat("concrete")
    M["wet"] = concrete_mat("concrete_wet", wet=True)
    M["mono"] = concrete_mat("monolith", heat=True)
    M["pipe_flow"] = flow_mat("pipe_flow")

    sun = K.link(bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")))
    sun.data.energy, sun.data.angle, sun.data.color = 4.6, rad(1.5), (1.0, 0.93, 0.82)
    sun.rotation_euler = (rad(38), 0, rad(35))
    canyon(M)
    heights = {}
    for i in range(NX):
        for j in range(NY):
            base = 34 + 10 * math.sin(i * 0.7 + j * 0.4) + RNG.uniform(-6, 6)
            heights[(i, j)] = round(max(18, base) / LIFT) * LIFT
    heights[PC] = round(36 / LIFT) * LIFT
    cols, wet = dam(M, heights)
    pc = col_xy(*PC)
    hp = heights[PC]
    top = pc + Vector((0, 0, hp + 0.9))
    bucket, stream = cableway(M, top + Vector((0.6, 0.4, 6.4)))

    hk, ins, ru, po, cr = S("hook"), S("inspector"), S("rumor"), S("pour"), S("crack")
    bl, li, pi, of, scn, on, lp = S("blocks"), S("lift"), S("pipes"), S("official"), S("scan"), S("only"), S("loop")

    # bucket sways, stream visible while pouring (hook, rumor, loop)
    for t, dx in ((0, 0.0), (D * 0.5, 0.5), (D, 0.0)):
        bucket.rotation_euler = (rad(2.5 * math.sin(t)), rad(2 * math.cos(t * 0.7)), 0)
        bucket.keyframe_insert("rotation_euler", frame=max(1, F(t)))
    gate = bucket.location + Vector((0, 0, -1.95))
    L_ = gate.z - top.z
    stream.location = (gate.x, gate.y, (gate.z + top.z) / 2)
    stream.scale = (1, 1, L_ / 2)
    K.show(stream, spans("hook", "rumor", "loop"))
    splash = H.ballistic("splash", [top + Vector((RNG.uniform(-0.4, 0.4), RNG.uniform(-0.4, 0.4), 0.05)) for _ in range(110)], M["wet"],
                         period=0.7, grav=9.8, r=0.028, seed=4)
    K.show(splash, spans("hook", "rumor", "loop"))

    # ---- people: inspector (VIC, white hard hat), two workers, the ghost (DET)
    insp, wk1, wk2, gh = (K.char(c, TAG) for c in ("VIC", "DET", "VIC", "DET"))
    H.dress(insp, M["shirt"])
    H.dress(wk1, M["denim"])
    H.dress(wk2, M["shirt"])
    ghost_worker(gh, M)
    for ch in (insp, wk1, wk2):
        a = ch["arm"]
        K.pose_reset(a)
        H.stand(a)
        a.location = (0, 0, 0)
        K.upd()
        hw, ht = K.bone_world(a, "head"), K.bone_world(a, "head", tail=True)
        hr = K.empty("hardhat", ht - Vector((0, 0, 0.03)))
        K.prim("S", (0.12, 0.135, 0.1), (0, 0, 0.0), m=M["helmet"], parent=hr, name="helmet", verts=20)
        K.prim("C", (0.16, 0.18, 0.006), (0, -0.02, -0.03), m=M["helmet"], parent=hr, name="brim", verts=24)
        K.bone_parent(hr, a, "head")
    ai, aw1, aw2, ag = insp["arm"], wk1["arm"], wk2["arm"], gh["arm"]
    # clipboard in the inspector's left hand
    K.pose_reset(ai)
    p_inspect(ai)
    K.upd()
    hl = K.bone_world(ai, "hand_l", tail=True)
    cb = K.box(-0.12, 0.12, -0.005, 0.005, -0.16, 0.16, M["plank"], bevel=0.003, name="clipboard")
    cb.location, cb.rotation_euler = hl + Vector((0.0, -0.06, 0.06)), (rad(60), 0, 0)
    K.bone_parent(cb, ai, "hand_l")
    ctop = pc + Vector((0, 0, hp))  # top of the poured column (forms around it)
    edge = col_xy(*PI) + Vector((0, 0, heights[PI]))
    H.perform(ai, [(0, D, edge + Vector((0.6, -2.8, 0)), edge + Vector((0.8, -2.8, 0)), -15, p_inspect, None, 1)])
    K.show(ai, spans("hook", "inspector", "lift", "loop"))
    H.perform(aw1, [(0, D, ctop + Vector((-2.4, -2.2, 0.9)), ctop + Vector((-2.2, -2.0, 0.9)), 20, p_work, None, 1)])
    H.perform(aw2, [(0, D, ctop + Vector((2.6, 1.8, 0.9)), ctop + Vector((2.5, 1.6, 0.9)), 200, p_work, None, 1)])
    for a in (aw1, aw2):
        K.show(a, spans("hook", "inspector", "rumor", "lift", "loop"))
    # the ghost falls into the wet pour, sinks, is seen inside (x-ray) - only in the rumor + only shots
    t_fall, t_in = W[21]["t0"], W[27]["t0"]
    gx = ctop + Vector((0.8, -0.4, 0))
    gxi = gx + Vector((0.1, 0, -2.4))
    H.perform(ag, [(0, hk[1], gxi, gxi + Vector((0, 0, -0.3)), 60, p_fall, None, 1),
                   (ru[0], t_fall, gx + Vector((0, 0, 7.0)), gx + Vector((0, 0, 6.6)), 30, p_fall, None, 1),
                   (t_fall, t_fall + 0.9, gx + Vector((0, 0, 6.6)), gx + Vector((0.1, 0, 0.2)), 50, p_fall, None, 1),
                   (t_fall + 0.9, lp[0], gx + Vector((0.1, 0, 0.2)), gx + Vector((0.1, 0, -1.6)), 60, p_fall, None, 1),
                   (lp[0], D, gxi + Vector((0, 0, 0.3)), gxi, 60, p_fall, None, 1)])
    K.show(ag, [(0, 1.5), (ru[0], ru[1]), (on[0], W[91]["t0"] + 0.4), (lp[1] - 1.0, D + 1)])
    q = qmark(M["cyan"], gx + Vector((0, -0.8, 4.2)), 1.0)
    K.pop(q, W[20]["t0"], ru[1])
    q0 = qmark(M["cyan"], gxi + Vector((1.4, -4.4, 0.6)), 0.35)
    K.pop(q0, 0.02, 1.5)
    K.pop(q0, lp[1] - 0.9)
    rum = K.box(pc.x - CW / 2 + 0.1, pc.x + CW / 2 - 0.1, pc.y - CW / 2 + 0.1, pc.y + CW / 2 - 0.1, 0, hp + 0.9, M["xray"], bevel=0, name="rumor_xray")
    K.show(rum, [(0, 1.5), (t_in - 0.1, ru[1]), (lp[1] - 1.0, D + 1)])
    HID = {"pc": [(0, 1.5), (t_in - 0.1, ru[1]), (lp[1] - 1.0, D + 1)], "wet": [(0, 1.5), (t_in - 0.1, ru[1]), (lp[1] - 1.0, D + 1)]}

    # ---- monolith (one giant pour) with heat + cracks; grid hidden meanwhile
    mono_sp = [(po[0], cr[1])]
    mono = base_box(-NX * CW / 2, NX * CW / 2, -NY * CW / 2, NY * CW / 2, 56, M["mono"], "monolith", bevel=0.3)
    K.show(mono, mono_sp)
    K.kscale(mono, [(F(po[0]), (1, 1, 0.05)), (F(po[0] + 0.9), (1, 1, 1.0))])
    H.key_val(M["mono"].node_tree, "HEAT", [(1, 0.0), (F(po[0] + 0.5), 0.0), (F(po[0] + 1.4), 1.0), (F(cr[1]), 0.6)], "LINEAR")
    hide_grid = [cols[k] for k in cols] + [wet]
    for o in hide_grid:
        if o is not cols[PC] and o is not wet:
            K.hide_during(o, mono_sp)
    K.hide_during(bpy.data.objects["forms"], mono_sp + [bl])
    HID["wet"].append(bl)
    tg1 = H.tag("ONE GIANT POUR?", Vector((0, -NY * CW / 2 - 1.5, 64)), 0, M, size=3.6)
    K.pop(tg1, W[32]["t0"], po[1])
    arc_root = K.empty("arc125", Vector((0, -NY * CW / 2 - 2.0, 30)), rot=(rad(90), 0, 0))
    for k in range(30):
        a = rad(90 - 12 * k)
        sg = K.prim("B", (1.3, 0.35, 0.3), (12 * math.cos(a), 12 * math.sin(a), 0), (0, 0, a + rad(90)), m=M["cyan"], parent=arc_root,
                    name="arc_seg", smooth=False)
        K.pop(sg, W[36]["t0"] + 1.6 * k / 30, cr[1])
    num = K.text3d("125 YEARS", 4.2, M["cyan"], (0, 0.0, 0), (0, 0, 0), parent=arc_root, extrude=0.25)
    num.data.align_y = "CENTER"
    K.pop(num, W[37]["t0"] - 0.1, cr[1])
    cracks = []
    for k, (sx, sz, dx, dz) in enumerate(((-28, 50, 0.3, -1), (-6, 54, -0.2, -1), (14, 48, 0.5, -1), (30, 40, -0.6, -1), (-20, 20, 1, 0.2),
                                          (6, 26, -1, -0.3))):
        segs = crack_line(M["red"], Vector((sx, -NY * CW / 2 - 0.25, sz)), (dx, 0, dz), n=10, step=2.4, seed=k)
        for n_, sg in enumerate(segs):
            K.pop(sg, W[42]["t0"] - 0.2 + 0.03 * n_ + 0.02 * k, cr[1])
        cracks += segs

    # ---- blocks rising (staggered), one lift growing with a 5 FT bar
    order = sorted(cols.keys(), key=lambda k: (k[0] + k[1] * 0.5 + RNG.uniform(0, 2)))
    for n_, k in enumerate(order):
        o = cols[k]
        ts = bl[0] + 2.6 * n_ / len(order)
        K.kscale(o, [(F(bl[0]) - 1, 1.0), (F(bl[0]), (1, 1, 0.02)), (F(ts), (1, 1, 0.02)), (F(ts + 0.5), (1, 1, 1.0))])
    btag = H.tag("ABOUT 215 BLOCKS", Vector((0, -NY * CW / 2 - 3, 52)), 0, M, size=2.2)
    K.pop(btag, W[49]["t0"], bl[1])
    lift_c = col_xy(PC[0] + 1, PC[1])
    lh = heights[(PC[0] + 1, PC[1])]
    lay = base_box(lift_c.x - CW / 2 + 0.15, lift_c.x + CW / 2 - 0.15, lift_c.y - CW / 2 + 0.15, lift_c.y + CW / 2 - 0.15, LIFT, M["wet"], "new_lift",
                   bevel=0.02)
    lay.location.z = lh
    K.kscale(lay, [(1, (1, 1, 0.01)), (F(li[0]), (1, 1, 0.01)), (F(W[53]["t0"]), (1, 1, 1.0))])
    K.show(lay, [(li[0], D)])
    bar = K.empty("dim5", lift_c + Vector((-CW / 2 - 0.4, -CW / 2 - 0.4, lh)))
    K.prim("B", (0.06, 0.06, LIFT / 2), (0, 0, LIFT / 2), m=M["cyan"], parent=bar, name="dimbar")
    for z, r in ((LIFT, 0), (0.0, 180)):
        K.poly("dimhead", [(0, 0.3), (-0.2, 0), (0.2, 0)], 0.05, M["cyan"], loc=(0, 0.03, z), rot=(rad(90), rad(r), 0), parent=bar)
    t5 = K.text3d("5 FT", 0.7, M["cyan"], (-0.9, 0, LIFT * 0.4), (rad(90), 0, 0), parent=bar, extrude=0.04)
    del t5
    K.pop(bar, W[52]["t0"], li[1])

    # ---- x-ray pipes set (one big cutaway column with coils + frost)
    K.box(XC.x - 40, XC.x + 40, XC.y - 40, XC.y + 40, -0.1, 0.0, K.mat("xc_floor", (0.01, 0.02, 0.04), 0.4), name="xc_floor", bevel=0)
    dome = K.prim("S", (45, 45, 45), XC, m=K.emis("xc_sky", (0.01, 0.035, 0.09), 1.0), name="xc_dome", verts=32)
    for pl in dome.data.polygons:
        pl.flip()
    gr = []
    for k in range(-10, 11):
        gr.append((XC.x + k * 3 - 0.03, XC.x + k * 3 + 0.03, XC.y - 30, XC.y + 30, 0.0, 0.02, 0))
        gr.append((XC.x - 30, XC.x + 30, XC.y + k * 3 - 0.03, XC.y + k * 3 + 0.03, 0.0, 0.02, 0))
    H.boxes("xc_grid", gr, [K.emis("cyan_dim", (0.2, 0.9, 1.0), 1.2)])
    ed = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            ed.append((XC.x + sx * 7.6 - 0.05, XC.x + sx * 7.6 + 0.05, XC.y + sy * 7.6 - 0.05, XC.y + sy * 7.6 + 0.05, 0, 10.0, 0))
        for z in (0.0, 10.0):
            ed.append((XC.x + sx * 7.6 - 0.05, XC.x + sx * 7.6 + 0.05, XC.y - 7.6, XC.y + 7.6, z - 0.05, z + 0.05, 0))
            ed.append((XC.x - 7.6, XC.x + 7.6, XC.y + sx * 7.6 - 0.05, XC.y + sx * 7.6 + 0.05, z - 0.05, z + 0.05, 0))
    H.boxes("xc_edges", ed, [M["cyan"]])
    ll = []
    for z in range(1, 7):
        for sx in (-1, 1):
            ll.append((XC.x + sx * 7.6 - 0.03, XC.x + sx * 7.6 + 0.03, XC.y - 7.6, XC.y + 7.6, z * LIFT - 0.03, z * LIFT + 0.03, 0))
            ll.append((XC.x - 7.6, XC.x + 7.6, XC.y + sx * 7.6 - 0.03, XC.y + sx * 7.6 + 0.03, z * LIFT - 0.03, z * LIFT + 0.03, 0))
    H.boxes("lift_lines", ll, [K.emis("cyan_dim", (0.2, 0.9, 1.0), 1.2)])
    coils = pipes(M, XC, levels=(2.0, 3.5, 5.0, 6.5), step=1.1)
    del coils
    fr_ = H.appear("pipe_frost", [XC + Vector((RNG.uniform(-7, 7), RNG.uniform(-7, 7), RNG.choice((2.0, 3.5, 5.0, 6.5, 8.0)) + 0.07)) for _ in range(600)],
                   M["frost"], pi[0] + 0.6, 3.0, r=0.03, seed=6)
    del fr_
    pt = H.tag("582 MILES\nOF PIPE", XC + Vector((0, -8.4, 11.5)), 0, M, size=0.7)
    K.pop(pt, W[62]["t0"], pi[1])
    it = H.tag("ICE WATER", XC + Vector((-4.5, -8.0, 9.2)), 0, M, size=0.45)
    K.pop(it, W[57]["t0"], pi[1])

    # ---- 96: rows of white hard hats on the crest (respectful), scanner + checks, red X on the ghost
    crest = col_xy(0, 0) + Vector((0, 0, 0))
    hats = K.empty("hats", Vector((0, -NY * CW / 2 + 2.5, 0)))
    zc = min(heights[(i, 0)] for i in range(NX))
    hats.location.z = 0
    FLD = Vector((6.0, -23.1, 0.0))  # memorial field on the canyon floor in front of the dam
    for n_ in range(96):
        i, j = n_ % 16, n_ // 16
        c = FLD + Vector((-6.0 + i * 0.8, -2.0 + j * 0.8, 0.02))
        hr_ = K.empty("memorial", c)
        K.prim("S", (0.17, 0.19, 0.13), (0, 0, 0), m=M["helmet"], parent=hr_, name="memorial_hat", verts=16)
        K.prim("C", (0.22, 0.24, 0.008), (0, 0, 0.0), m=M["helmet"], parent=hr_, name="memorial_brim", verts=20)
        K.pop(hr_, of[0] + 0.012 * n_, of[1] + 20)
    del crest, zc
    mt = H.tag("96 OFFICIAL\nDEATHS", FLD + Vector((6.9, -0.6, 1.25)), -20, M, size=0.16)
    K.pop(mt, W[71]["t0"], of[1])
    scanner = K.box(-NX * CW / 2 - 2, NX * CW / 2 + 2, -NY * CW / 2 - 2, NY * CW / 2 + 2, -0.08, 0.08, K.fx("scanfx", (0.2, 1.0, 0.35), 5.0, "flat", alpha=0.35),
                    bevel=0, name="scanner")
    for f, z in ((F(scn[0]), 52.0), (F(scn[1]), 2.0)):
        scanner.location.z = z
        scanner.keyframe_insert("location", frame=f)
    K.show(scanner, [scn])
    xr_cols = []
    for k, o in cols.items():
        x = o.copy()
        x.data = o.data
        x.material_slots[0].link = "OBJECT"
        x.material_slots[0].material = M["xray"]
        K.link(x)
        x.animation_data_clear()
        x.scale = (1, 1, 1)
        xr_cols.append(x)
        K.show(x, [scn, on])
    for o in cols.values():
        if o is cols[PC]:
            HID["pc"] += [scn, on]
        else:
            K.hide_during(o, [scn, on])
    K.hide_during(bpy.data.objects["forms"], [scn, on])
    HID["wet"] += [scn, on]
    K.hide_during(cols[PC], sorted(HID["pc"]))
    K.hide_during(wet, sorted(HID["wet"]))
    net = []
    for (i, j), o in cols.items():
        if (i + j) % 2 == 0:
            c = col_xy(i, j)
            for z in (6.0, 18.0, 30.0):
                if z < heights[(i, j)] - 2:
                    seg = K.prim("C", (0.12, 0.12, CW / 2 - 0.6), c + Vector((0, 0, z)), (0, rad(90), 0), m=M["pipe_flow"], name="net_pipe", verts=8)
                    net.append(seg)
    for o in net:
        K.show(o, [scn, on])
    checks = []
    for k, ((i, j), o) in enumerate(list(cols.items())[::3]):
        c = col_xy(i, j)
        ck = K.poly("check", K.check_pts(4.0), 0.3, M["green"], loc=c + Vector((0, -CW / 2 - 0.5, heights[(i, j)] - 6)), rot=(rad(90), 0, 0))
        K.pop(ck, scn[0] + 0.15 + 1.4 * (52 - heights[(i, j)]) / 50, scn[1])
        checks.append(ck)
    nt_ = H.tag("NONE SEALED\nINSIDE", Vector((0, -NY * CW / 2 - 2.0, 58)), 0, M, size=1.8)
    K.pop(nt_, W[78]["t0"], scn[1])
    gx2 = K.poly("redX", K.x_pts(6.0, w=0.14), 0.3, M["red"], loc=gx + Vector((0, -3.6, 0.5)), rot=(rad(90), 0, 0))
    K.pop(gx2, W[91]["t0"], on[1])
    ot = H.tag("PIPES, NOT PEOPLE", Vector((0, -NY * CW / 2 - 2.0, 58)), 0, M, size=1.8)
    K.pop(ot, W[90]["t0"], on[1])

    # ---- extra fill from the canyon bounce
    K.light("AREA", Vector((0, -120, 60)), 12000, (1.0, 0.75, 0.55), size=(120, 40), name="canyon_bounce", target=Vector((0, 0, 25)))
    tag_bc = H.tag("BLACK CANYON\n1933", edge + Vector((-6.0, -6.5, 3.2)), 15, M, size=0.4)
    K.pop(tag_bc, W[13]["t0"] - 0.1, ins[1])

    # ---------------------------------------------------------------- cameras
    a, b = hk  # HOOK: macro on the concrete stream into the wet pour -> crane back to the whole canyon
    K.cam_shot("hook", a, b, [(0.0, gxi + Vector((1.9, -5.2, 0.9)), gxi + Vector((0, 0, 0.2))),
                              (0.3, gxi + Vector((4.5, -11.0, 3.5)), gxi + Vector((0, 0, 0.8))),
                              (0.7, top + Vector((24, -70, 24)), top + Vector((-4, 0, -8))),
                              (1.0, top + Vector((40, -125, 30)), Vector((0, 0, 28)))],
               lens=[(0.0, 40), (0.3, 30), (0.7, 24), (1.0, 22)], fstop=2.8,
               focus=[(0.0, gxi), (0.3, gxi), (0.75, Vector((0, 0, 30)))], noise=1.1)
    ih = ai.location + Vector((0, 0, 1.7))
    a, b = ins  # low-angle hero on the inspector at the column edge, canyon behind
    K.cam_shot("inspector", a, b, [(0.0, ih + Vector((1.8, -2.8, -1.25)), ih + Vector((0, 0, 0.1))),
                                   (1.0, ih + Vector((-1.4, -3.0, -1.1)), ih + Vector((0, 0, 0.2)))], lens=(22, 24), fstop=2.8,
               focus=ih, whip_in=-75, noise=1.2)
    a, b = ru  # follow the ghost down into the pour, then x-ray side view with the question mark
    u_in = (t_in - a) / (b - a)
    K.cam_shot("rumor", a, b, [(0.0, gx + Vector((5.0, -6.5, 8.5)), gx + Vector((0, 0, 6.0))),
                               ((t_fall - a) / (b - a), gx + Vector((4.0, -6.0, 6.0)), gx + Vector((0, 0, 5.5))),
                               (u_in, gx + Vector((3.0, -7.0, 2.6)), gx + Vector((0, 0, 0.5))),
                               (1.0, gx + Vector((-1.0, -9.0, -4.0)), gx + Vector((0, 0, -1.8)))], lens=(26, 30), fstop=4.0,
               focus=[(0.0, gx + Vector((0, 0, 6))), (u_in, gx), (1.0, gx + Vector((0, 0, -1.4)))], whip_in=70, noise=1.0)
    a, b = po  # the monolith rises (one giant pour)
    K.cam_shot("pour", a, b, [(0.0, Vector((-34, -110, 16)), Vector((0, 0, 24))),
                              (1.0, Vector((-8, -125, 30)), Vector((0, 0, 30)))], lens=(22, 24), fstop=8, focus=Vector((0, -20, 28)), whip_in=-75, noise=0.8)
    a, b = cr  # 125-year arc, push to the cracking face
    K.cam_shot("crack", a, b, [(0.0, Vector((25, -95, 32)), Vector((0, -20, 30))),
                               (0.6, Vector((8, -70, 34)), Vector((0, -20, 32))),
                               (1.0, Vector((-6, -48, 36)), Vector((-6, -20, 38)))], lens=(24, 30), fstop=5.6,
               focus=[(0.0, Vector((0, -22, 30))), (0.7, Vector((-6, -21, 40)))], whip_in=75, noise=0.9)
    a, b = bl  # high orbit while the blocks rise
    keys = []
    for u, ang, rr_, h in ((0.0, -125, 75, 75), (0.5, -90, 72, 70), (1.0, -55, 72, 62)):
        keys.append((u, Vector((rr_ * math.cos(rad(ang)), rr_ * math.sin(rad(ang)), h)), Vector((0, 0, 18))))
    K.cam_shot("blocks", a, b, keys, lens=(22, 24), fstop=8, focus=Vector((0, 0, 20)), whip_in=-70, noise=0.8)
    lc = lift_c + Vector((0, 0, lh))
    a, b = li  # one 5 ft lift rises, the inspector watches
    K.cam_shot("lift", a, b, [(0.0, lc + Vector((-9.0, -10.5, 3.2)), lc + Vector((-1, 0, 0.6))),
                              (1.0, lc + Vector((-5.5, -11.5, 2.2)), lc + Vector((-2, 0, 0.8)))], lens=(28, 32), fstop=4.0,
               focus=lc + Vector((-CW / 2, -CW / 2, 0.8)), whip_in=80, noise=1.0)
    a, b = pi  # fly through the cooling coils (x-ray column)
    K.cam_shot("pipes", a, b, [(0.0, XC + Vector((-9.5, -12.0, 9.0)), XC + Vector((0, 0, 4.5))),
                               (0.45, XC + Vector((-4.0, -6.2, 4.3)), XC + Vector((2, 2, 4.2))),
                               (1.0, XC + Vector((3.5, 2.0, 4.25)), XC + Vector((8, 9, 4.0)))], lens=(22, 20), fstop=4.0,
               focus=[(0.0, XC + Vector((0, -3, 5))), (0.5, XC + Vector((1, 1, 4.2))), (1.0, XC + Vector((6, 7, 4.2)))], whip_in=-75, noise=1.0)
    a, b = of  # crane along the rows of white hard hats
    hz = heights[(5, 0)]
    K.cam_shot("official", a, b, [(0.0, FLD + Vector((-8.5, -6.5, 1.1)), FLD + Vector((-2.0, 0.5, 0.6))),
                                  (1.0, FLD + Vector((9.5, -6.8, 2.2)), FLD + Vector((4.5, 0.5, 1.4)))], lens=(26, 28), fstop=4.0,
               focus=[(0.0, FLD + Vector((-3, -1, 0.1))), (1.0, FLD + Vector((6, -0.6, 1.0)))], whip_in=75, noise=1.0)
    del hz
    a, b = scn  # green scanner sweeps down the x-ray dam, checks pop
    K.cam_shot("scan", a, b, [(0.0, Vector((-45, -95, 50)), Vector((0, 0, 30))),
                              (1.0, Vector((-15, -100, 20)), Vector((0, 0, 18)))], lens=(24, 24), fstop=8, focus=Vector((0, -20, 25)), whip_in=-75, noise=0.8)
    a, b = on  # orbit the x-ray dam: glowing pipes, the ghost gets a red X
    K.cam_shot("only", a, b, [(0.0, gx + Vector((22, -32, 18)), gx + Vector((0, 0, -2))),
                              (1.0, gx + Vector((-8, -30, 10)), gx + Vector((0, 0, -1)))], lens=(26, 30), fstop=5.6,
               focus=gx, whip_in=75, noise=0.9)
    a, b = lp  # LOOP: back to the stream macro = frame 0
    K.cam_shot("loop", a, b, [(0.0, top + Vector((40, -125, 30)), Vector((0, 0, 28))),
                              (0.55, gxi + Vector((4.5, -11.0, 3.5)), gxi + Vector((0, 0, 0.8))),
                              (1.0, gxi + Vector((1.9, -5.2, 0.9)), gxi + Vector((0, 0, 0.2)))],
               lens=[(0.0, 22), (0.55, 30), (1.0, 40)], fstop=2.8,
               focus=[(0.0, Vector((0, 0, 30))), (0.6, gxi), (1.0, gxi)], whip_in=-70, noise=1.1)

    cap = K.captions_ref(sc, W, D, proj.get("hook_text", "BODIES IN\nTHE DAM?"), ("BODIES",), 3.0)
    K.compositor(sc, cap)
    print(f"BUILD_OK objects={len(bpy.data.objects)} frames={sc.frame_end} D={D} shots={len(K.G['shots'])}")
