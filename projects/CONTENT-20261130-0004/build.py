"""CONTENT-20261130-0004 "Money Cops" - type D POV history short built to REFERENCE_12 / CLAUDE.md 15.

One location: a counterfeiter's print shop in Washington, 1865, at night (crime = dark blue night + amber gas light),
plus the street outside it. You are a Treasury agent. Hero props: the platen press, fake notes, the magnifier.
- think bubble: what people imagine (agents guarding a white mansion) - popped by a red X;
- table of notes from hundreds of banks (many colours), a fake slipped into a stack (red outline = danger);
- a pie of note stacks with a cyan rotation arc 1/3 -> 1/2 counterfeit; the raid; calendar 1865 -> 1901;
- spinning newspaper (no violence shown); a row of agents in dark suits holding magnifiers = money cops.
All banks, papers and shop names are fictional. People are MPFB (CC0) VIC/DET clones in recoloured suits.
"""
import json
import math
import os
import random
import sys

import bpy
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "kit"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import povkit as K  # noqa: E402
import dushkit as H  # noqa: E402
import timeline as tl  # noqa: E402

rad, F = math.radians, K.F
RNG = random.Random(1865)
TAG = "kit-chars-v2"
PP = Vector((2.7, 1.0, 0.0))      # platen press
TB = Vector((-2.6, 0.9, 0.85))    # table top centre
STK = Vector((-1.62, 0.55, 0.85)) # note stack on the table
PIE = Vector((0.9, 2.55, 0.0))    # pie tray on the floor
BUB = Vector((-1.7, -5.45, 3.25)) # thought bubble centre
G_S = {}


def S(n):
    return G_S[n]


def spans(*names):
    return [S(n) for n in names]


def world(sc):
    w = bpy.data.worlds.new("night")
    w.use_nodes = True
    nt = w.node_tree
    N, L = nt.nodes, nt.links
    bg = next(n for n in N if n.type == "BACKGROUND")
    tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ")
    L.new(tc.outputs["Generated"], sep.inputs[0])
    cr = N.new("ShaderNodeValToRGB")
    cr.color_ramp.elements[0].position, cr.color_ramp.elements[0].color = 0.0, (0.03, 0.06, 0.14, 1)
    cr.color_ramp.elements[1].position, cr.color_ramp.elements[1].color = 0.45, (0.004, 0.008, 0.03, 1)
    L.new(sep.outputs["Z"], cr.inputs["Fac"])
    L.new(cr.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = 1.0
    sc.world = w


def gas_lamp(M, at, wall=False, power=60):
    root = K.empty("gaslamp", at)
    if wall:
        K.prim("C", (0.02, 0.02, 0.15), (0, 0, -0.18), m=M["brass"], parent=root, name="arm", verts=8)
    K.prim("C", (0.07, 0.07, 0.11), (0, 0, 0), m=M["lamp_glow"], parent=root, name="glass", verts=12)
    K.prim("C", (0.09, 0.09, 0.015), (0, 0, 0.12), m=M["brass"], parent=root, name="cap", verts=12)
    K.light("POINT", Vector(at) + Vector((0, 0, 0.02)), power, (1.0, 0.6, 0.28), size=0.06, name="gas")
    return root


def note(M, name, at, rz=0.0, m=None):
    return K.prim("B", (0.078, 0.033, 0.00045), at, (0, 0, rad(rz)), m=m or M["note"], name=name, smooth=False)


# ---------------------------------------------------------------- sets
def shop(M):
    mats = [M["brick"], M["floor"], M["beam"], M["win_lit"], M["trim"], M["glass_dark"], M["shutter"]]
    it = []
    # interior shell: floor, ceiling, walls (front wall has a door gap and a moonlit window gap)
    it += [(-5.25, 5.25, -4.25, 4.25, -0.1, 0.0, 1), (-5.25, 5.25, -4.25, 4.25, 3.6, 3.8, 2)]
    it += [(-5.25, -5.0, -4.25, 4.25, 0, 3.6, 0), (5.0, 5.25, -4.25, 4.25, 0, 3.6, 0), (-5.0, 5.0, 4.0, 4.25, 0, 3.6, 0)]
    it += [(-5.0, -0.6, -4.25, -4.0, 0, 3.6, 0), (0.6, 2.4, -4.25, -4.0, 0, 3.6, 0), (3.6, 5.0, -4.25, -4.0, 0, 3.6, 0),
           (-0.6, 0.6, -4.25, -4.0, 2.3, 3.6, 0), (2.4, 3.6, -4.25, -4.0, 0, 1.1, 0), (2.4, 3.6, -4.25, -4.0, 2.5, 3.6, 0)]
    for x in (-3.5, -1.2, 1.2, 3.5):  # ceiling beams
        it.append((x - 0.12, x + 0.12, -4.0, 4.0, 3.35, 3.6, 2))
    # facade above the shop + neighbours (street side y = -4.25), upper windows (some lit)
    it += [(-15, 15, -4.25, -4.0, 3.6, 8.2, 0), (-15, -5.25, -4.25, 6, 0, 8.2, 0), (5.25, 15, -4.25, 6, 0, 8.2, 0)]
    for x in (-13, -10, -7, -3.5, 0, 3.5, 7, 10, 13):
        lit = 3 if RNG.random() < 0.4 else 5
        it.append((x - 0.55, x + 0.55, -4.32, -4.25, 4.6, 6.3, lit))
        it.append((x - 0.7, x + 0.7, -4.4, -4.25, 4.45, 4.6, 4))
        if abs(x) > 5.5:
            it.append((x - 0.55, x + 0.55, -4.32, -4.25, 0.9, 2.6, 3 if RNG.random() < 0.5 else 6))
    it.append((-15, 15, -4.5, -4.25, 8.0, 8.4, 4))
    # across the street (y = -16) a dark row with a few lit windows
    it.append((-60, 60, -28, -16, 0, 10, 0))
    for x in range(-56, 57, 4):
        for z in (1.2, 4.6, 7.6):
            it.append((x - 0.6, x + 0.6, -16.07, -16.0, z, z + 1.7, 3 if RNG.random() < 0.25 else 5))
    it += [(-60, 60, -16, -6, -0.1, 0.0, 1), (-60, 60, -6, -4.25, -0.1, 0.12, 1)]
    H.boxes("shop_shell", it, mats)
    # street cobbles override + sidewalk
    K.box(-60, 60, -16, -6.0, -0.09, 0.005, M["cobble"], name="street", bevel=0)
    K.box(-60, 60, -6.0, -4.25, -0.09, 0.125, M["walk"], name="sidewalk", bevel=0)
    # the door (hinged at x = -0.6, swings inward)
    door = K.empty("door_hinge", (-0.6, -4.12, 0))
    K.box(0.0, 1.2, -0.05, 0.05, 0.0, 2.3, M["door"], parent=door, bevel=0.01, name="door")
    K.prim("S", (0.035, 0.035, 0.035), (1.05, -0.08, 1.05), m=M["brass"], parent=door, name="knob", verts=10)
    # sign over the door
    K.box(-1.9, 1.9, -4.42, -4.3, 2.55, 3.25, M["sign"], name="signboard", bevel=0.02)
    K.text3d("HOLLIS & SON  PRINTERS", 0.26, M["gold_paint"], (0, -4.45, 2.9), (rad(90), 0, 0), extrude=0.008).data.align_y = "CENTER"
    # moonlit window: shutters half open + cold light
    K.box(2.4, 2.95, -4.5, -4.42, 1.1, 2.5, M["shutter"], name="shutter_l", bevel=0.01)
    K.light("AREA", (3.0, -5.6, 2.2), 260, (0.45, 0.6, 1.0), size=(1.2, 1.4), name="moon_window", target=(1.5, 0.5, 0.6))
    # ---- press (platen jobber): frame, bed, platen on a hinge, flywheel, ink disc
    pr = K.empty("press", PP)
    for y in (-0.42, 0.42):
        K.box(-0.35, 0.55, y - 0.05, y + 0.05, 0.0, 1.45, M["iron"], parent=pr, bevel=0.02, name="press_side")
    K.box(-0.32, 0.5, -0.42, 0.42, 0.0, 0.2, M["iron"], parent=pr, bevel=0.02, name="press_base")
    K.box(-0.3, -0.2, -0.36, 0.36, 0.75, 1.4, M["iron"], parent=pr, bevel=0.01, name="press_bed")
    K.box(-0.33, -0.3, -0.3, 0.3, 0.82, 1.32, M["type"], parent=pr, bevel=0.0, name="type_form")
    platen = K.empty("platen_hinge", (-0.36, 0, 0.72), parent=pr)
    K.box(-0.08, -0.02, -0.34, 0.34, 0.05, 0.66, M["steel"], parent=platen, bevel=0.01, name="platen")
    sheet = K.box(-0.084, -0.081, -0.15, 0.15, 0.2, 0.52, M["sheet"], parent=platen, bevel=0, name="platen_sheet")
    del sheet
    fw = K.empty("flywheel", (0.2, 0.58, 0.9), parent=pr, rot=(rad(90), 0, 0))
    K.prim("T", (0.48, 0.035), (0, 0, 0), m=M["iron"], parent=fw, name="fw_rim")
    for k in range(6):
        K.prim("B", (0.47, 0.014, 0.014), (0, 0, 0), (0, 0, rad(30 * k)), m=M["iron"], parent=fw, name="spoke")
    fc = fw.driver_add("rotation_euler", 2)
    fc.driver.expression = "frame * 0.18"
    K.prim("C", (0.26, 0.26, 0.012), (-0.05, 0, 1.55), m=M["ink"], parent=pr, name="ink_disc", verts=32)
    for y in (-0.2, 0.2):
        K.prim("C", (0.035, 0.035, 0.3), (-0.25, y, 1.45), (rad(90), 0, 0), m=M["rubber"], parent=pr, name="roller", verts=12)
    K.box(-1.0, -0.4, -0.35, 0.35, 0.85, 0.88, M["wood"], parent=pr, bevel=0.005, name="feed_board")
    plates = []
    for k, y in enumerate((-0.15, 0.15)):
        p = K.box(-0.82, -0.56, y - 0.12, y + 0.12, 0.88, 0.89, M["copper"], parent=pr, bevel=0.002, name="plate")
        plates.append(p)
    # ---- room dressing (>= 30 props)
    K.box(TB.x - 1.3, TB.x + 1.3, TB.y - 0.65, TB.y + 0.65, 0.8, 0.85, M["wood"], bevel=0.01, name="table_top")
    for dx in (-1.2, 1.2):
        for dy in (-0.55, 0.55):
            K.box(TB.x + dx - 0.04, TB.x + dx + 0.04, TB.y + dy - 0.04, TB.y + dy + 0.04, 0, 0.8, M["wood"], bevel=0.005, name="leg")
    for i, (x, y) in enumerate(((-4.4, 3.4), (-3.6, 3.5), (4.3, 3.3), (4.4, -3.3), (-4.3, -3.4), (3.4, 3.5))):
        K.box(x - 0.35, x + 0.35, y - 0.3, y + 0.3, 0, 0.55, M["crate"], bevel=0.01, name="crate")
        if i % 2 == 0:
            K.box(x - 0.3, x + 0.3, y - 0.25, y + 0.25, 0.55, 0.9, M["crate"], bevel=0.01, name="crate2")
    for k in range(5):  # type cases
        K.box(4.55, 4.98, -2.4 + k * 0.5, -2.0 + k * 0.5, 0.9, 1.0 + 0.0, M["wood"], bevel=0.005, name="type_case")
    K.box(4.5, 5.0, -2.5, 0.2, 0.0, 0.9, M["wood"], bevel=0.01, name="cabinet")
    for k in range(9):  # ink cans + paper reams
        x, y = RNG.uniform(4.6, 4.9), RNG.uniform(-2.4, 0.0)
        K.prim("C", (0.06, 0.06, 0.07), (x, y, 1.07), m=M["ink_can"], name="ink_can", verts=12)
    for k in range(6):
        K.box(-4.9, -4.5, -0.5 + k * 0.5, -0.1 + k * 0.5, 0, 0.3 + 0.1 * (k % 3), M["paper"], bevel=0.003, name="ream")
    for x, y in ((-4.0, -2.9), (4.0, 2.6)):
        K.put("wooden_barrels_01", (x, y, 0), rotz=RNG.uniform(0, 90), height=1.0)
    K.put("painted_wooden_chair_01", (-2.6, -0.2, 0), rotz=200, height=0.95)
    K.put("wooden_bucket_01", (1.4, 2.0, 0), height=0.35)
    K.put("vintage_oil_lamp", (TB.x + 0.9, TB.y + 0.4, 0.85), height=0.38)
    for x, y, z, w in ((-4.97, 2.4, 2.2, 1), (4.97, -1.0, 2.2, 1), (-4.97, -2.8, 2.2, 1), (1.0, 3.97, 2.3, 1)):
        gas_lamp(M, (x, y, z), wall=True, power=45)
    gas_lamp(M, (TB.x, TB.y, 2.35), power=70)
    K.prim("C", (0.008, 0.008, 0.6), (TB.x, TB.y, 2.95), m=M["brass"], name="lamp_chain", verts=6)
    # ---- hanging sheets of fresh fakes on drying lines
    for y in (-2.6, -1.6, 0.2):
        K.prim("C", (0.006, 0.006, 4.6), (0, y, 2.72), (0, rad(90), 0), m=M["string"], name="line", verts=6)
        x = -4.4
        while x < 4.4:
            sh = K.box(x - 0.17, x + 0.17, y - 0.002, y + 0.002, 2.38, 2.7, M["sheet"], bevel=0, name="hang_sheet")
            sh.rotation_euler = (rad(RNG.uniform(-6, 6)), 0, rad(RNG.uniform(-8, 8)))
            K.box(x - 0.015, x + 0.015, y - 0.01, y + 0.01, 2.66, 2.74, M["wood"], bevel=0, name="clip")
            x += RNG.uniform(0.42, 0.5)
    return {"door": door, "platen": platen, "plates": plates, "press": pr}


def exterior(M):
    for x in (-12, -4, 6, 14):
        K.prim("C", (0.05, 0.05, 1.7), (x, -5.75, 1.82), m=M["iron"], name="lamp_post", verts=10)
        gas_lamp(M, (x, -5.75, 3.62), power=150)
    # capitol-like dome far down the street (moonlit)
    d = Vector((-175, -30, 0))
    K.box(d.x - 55, d.x + 55, d.y - 20, d.y + 20, 0, 22, M["marble"], name="cap_block", bevel=0)
    K.prim("C", (15, 15, 9), d + Vector((0, 0, 31)), m=M["marble"], name="drum", verts=48)
    for k in range(24):
        a = 2 * math.pi * k / 24
        K.prim("C", (0.6, 0.6, 8), d + Vector((16.2 * math.cos(a), 16.2 * math.sin(a), 30)), m=M["marble"], name="col", verts=8)
    K.prim("S", (15, 15, 17), d + Vector((0, 0, 40)), m=M["marble"], name="dome", verts=40)
    K.prim("C", (2.4, 2.4, 4), d + Vector((0, 0, 59)), m=M["marble"], name="lantern", verts=16)
    for i in range(6):  # parked carriages / crates on the street side
        x = RNG.uniform(-50, 40)
        if -8 < x < 8:
            continue
        K.box(x - 1.2, x + 1.2, -9.2, -7.8, 0.5, 1.9, M["carriage"], bevel=0.05, name="carriage")
        for wx in (-0.9, 0.9):
            for wy in (-9.25, -7.75):
                K.prim("T", (0.5, 0.04), (x + wx, wy, 0.5), (rad(90), 0, 0), m=M["iron"], name="wheel")
    for x in (-7.5, -6.6, 4.2, 9.5):
        K.put("wooden_barrels_01", (x, -4.9, 0.12), rotz=RNG.uniform(0, 90), height=1.0)
    K.put("wooden_crate_02", (-9.0, -4.8, 0.12), rotz=20, height=0.7)


def bubble(M):
    root = K.empty("bubble", BUB)
    K.prim("C", (0.95, 0.95, 0.02), (0, 0.06, 0), (rad(90), 0, 0), m=M["bubble_in"], parent=root, name="bub_back", verts=40)
    for k in range(14):
        a = 2 * math.pi * k / 14
        r = 0.95 + 0.06 * (k % 2)
        K.prim("S", (0.3, 0.12, 0.3), (r * math.cos(a), 0.02, r * math.sin(a) * 0.82), m=M["cloud"], parent=root, name="puff", verts=16)
    for k, (dx, dz, r) in enumerate(((0.35, -1.25, 0.14), (0.25, -1.55, 0.09), (0.15, -1.78, 0.06))):
        K.prim("S", (r, r * 0.6, r), (dx, 0.02, dz), m=M["cloud"], parent=root, name="puff_t", verts=12)
    # diorama: white mansion with a portico, lawn, flag and tiny guards in dark suits
    dio = K.empty("diorama", (0, -0.05, -0.32), parent=root)
    K.box(-0.7, 0.7, -0.05, 0.25, -0.12, -0.08, M["lawn"], parent=dio, bevel=0, name="lawn")
    K.box(-0.5, 0.5, 0.05, 0.25, -0.08, 0.3, M["marble"], parent=dio, bevel=0.003, name="mansion")
    for k in range(6):
        K.prim("C", (0.018, 0.018, 0.17), (-0.2 + k * 0.08, 0.0, 0.1), m=M["marble"], parent=dio, name="col", verts=8)
    K.poly("pediment", [(-0.25, 0), (0.25, 0), (0, 0.1)], 0.07, M["marble"], loc=(0, 0.04, 0.27), rot=(rad(90), 0, 0), parent=dio)
    for k in range(4):
        K.box(-0.4 + k * 0.08 + (0.48 if k > 1 else 0), -0.36 + k * 0.08 + (0.48 if k > 1 else 0), 0.04, 0.05, 0.12, 0.2, M["glass_dark"], parent=dio,
              bevel=0, name="dio_win")
    K.prim("C", (0.004, 0.004, 0.08), (0.0, 0.15, 0.38), m=M["iron"], parent=dio, name="flagpole", verts=6)
    K.box(0.0, 0.07, 0.149, 0.151, 0.4, 0.44, M["flag_red"], parent=dio, bevel=0, name="flag")
    for k in range(5):
        g = K.empty("guard", (-0.36 + k * 0.18, -0.08, -0.08), parent=dio)
        K.prim("C", (0.018, 0.014, 0.045), (0, 0, 0.045), m=M["suit_dark"], parent=g, name="g_body", verts=8)
        K.prim("S", (0.014, 0.014, 0.016), (0, 0, 0.105), m=M["skin"], parent=g, name="g_head", verts=8)
    return root


def bank_tags(M):
    out = []
    for k, (name, dx, dy, rz) in enumerate((("FARMERS BANK", -0.9, 0.42, -8), ("MERCHANTS BANK", -0.1, 0.5, 6), ("CANAL BANK", 0.7, 0.38, -4),
                                            ("UNION BANK", -0.6, -0.35, 10), ("MILLERS BANK", 0.3, -0.42, -12))):
        t = H.tag(name, TB + Vector((dx, dy, 0.17)), rz, M, size=0.045)
        out.append(t)
    return out


# ---------------------------------------------------------------- poses
def p_stand(a):
    H.stand(a)
    H.arms_down(a)


def p_mag(a):
    H.stand(a)
    H.hold_up(a, "r", (0.0, -0.6, 0.8))
    K.aim(a, "upperarm_l", (0.18, -0.4, -0.75))
    K.aim(a, "lowerarm_l", (-0.12, -1, 0.2))
    K.aim(a, "head", (-0.05, -0.45, 1))


def p_work(a):
    H.stand(a, lean=-0.18)
    for s, x in ((1, "l"), (-1, "r")):
        K.aim(a, f"upperarm_{x}", (0.15 * s, -0.6, -0.6))
        K.aim(a, f"lowerarm_{x}", (0.05 * s, -1, -0.15))
    K.aim(a, "head", (0, -0.5, 1))


def p_up(a):
    H.stand(a)
    H.hands_up(a)


def w0(a):
    H.walk(a, 0)


def w1(a):
    H.walk(a, 1)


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
    sc.view_settings.exposure = 0.2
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
    M = {"brick": phm("brick_wall_005", 2.0, (0.95, 0.8, 0.72), (0.4, 0.2, 0.14)),
         "floor": phm("wood_floor_deck", 1.5, (0.85, 0.7, 0.55), (0.25, 0.15, 0.08)),
         "cobble": phm("cobblestone_floor_04", 3.0, (0.7, 0.75, 0.85), (0.2, 0.2, 0.22)),
         "walk": phm("concrete_floor_02", 3.0, (0.7, 0.72, 0.8), (0.3, 0.3, 0.32)),
         "beam": K.mat("beam", (0.12, 0.07, 0.04), 0.7), "win_lit": K.emis("win_lit", (1.0, 0.65, 0.3), 2.5),
         "trim": K.mat("trim", (0.55, 0.5, 0.42), 0.6), "glass_dark": K.mat("glass_dark", (0.02, 0.03, 0.05), 0.08, metal=0.3),
         "shutter": K.mat("shutter", (0.06, 0.16, 0.14), 0.6), "door": K.mat("door", (0.16, 0.08, 0.04), 0.5),
         "brass": K.mat("brass", (0.8, 0.56, 0.25), 0.3, metal=1.0), "lamp_glow": K.emis("lamp_glow", (1.0, 0.62, 0.3), 14.0),
         "sign": K.mat("sign", (0.04, 0.08, 0.06), 0.5), "gold_paint": K.mat("gold_paint", (0.95, 0.7, 0.25), 0.3, metal=1.0),
         "iron": K.mat("iron", (0.05, 0.05, 0.055), 0.4, metal=0.85), "steel": K.mat("steel", (0.35, 0.36, 0.38), 0.3, metal=1.0),
         "type": K.mat("type", (0.08, 0.07, 0.07), 0.3, metal=0.9), "ink": K.mat("ink", (0.02, 0.02, 0.03), 0.15, coat=0.8),
         "rubber": K.mat("rubber", (0.04, 0.04, 0.04), 0.5), "wood": K.mat("wood", (0.3, 0.17, 0.08), 0.6),
         "copper": K.mat("copper", (0.85, 0.45, 0.25), 0.25, metal=1.0), "crate": phm("brown_planks_05", 1.0, (1.0, 0.85, 0.7), (0.35, 0.2, 0.1)),
         "paper": K.mat("paper", (0.92, 0.88, 0.76), 0.8), "ink_can": K.mat("ink_can", (0.1, 0.12, 0.2), 0.35, metal=0.6),
         "string": K.mat("string", (0.8, 0.75, 0.6), 0.9), "marble": K.mat("marble", (0.85, 0.86, 0.9), 0.5),
         "carriage": K.mat("carriage", (0.05, 0.05, 0.06), 0.4, coat=0.5), "bubble_in": K.emis("bubble_in", (0.08, 0.16, 0.35), 1.2),
         "cloud": K.emis("cloud", (0.9, 0.95, 1.0), 2.2), "lawn": K.mat("lawn", (0.08, 0.3, 0.06), 0.8),
         "flag_red": K.mat("flag_red", (0.7, 0.05, 0.04), 0.7), "suit_dark": K.mat("suit_dark", (0.02, 0.02, 0.025), 0.6),
         "skin": K.mat("skin", (0.6, 0.42, 0.32), 0.5), "felt": K.mat("felt", (0.02, 0.02, 0.025), 0.8),
         "cap": K.mat("cap", (0.22, 0.18, 0.14), 0.9), "cyan": K.emis("cyan", (0.2, 0.9, 1.0), 7.0),
         "red": K.emis("redx", (1.0, 0.08, 0.05), 9.0), "green": K.emis("green", (0.2, 1.0, 0.3), 9.0),
         "ink_red": K.mat("ink_red", (0.7, 0.02, 0.02), 0.5), "glass": K.mat("mag_glass", (0.85, 0.9, 0.95), 0.02, trans=1.0),
         "tray": K.mat("tray", (0.06, 0.04, 0.03), 0.4, coat=0.6)}
    M["note"] = H.note_mat("note", (0.62, 0.68, 0.52), (0.05, 0.2, 0.1))
    M["note_multi"] = H.note_mat("note_multi", (0.66, 0.6, 0.46), (0.12, 0.1, 0.3), multi=True)
    M["sheet"] = H.note_mat("sheet", (0.62, 0.68, 0.52), (0.05, 0.2, 0.1), tile=2)
    red_hull = K.fx("fake_glow", (1.0, 0.08, 0.05), 12.0, "hull")
    green_hull = K.fx("clue_glow", (0.2, 1.0, 0.3), 10.0, "hull")
    ink = M["paper"]

    sh = shop(M)
    exterior(M)
    bub = bubble(M)
    K.light("SUN", (0, 0, 20), 1.4, (0.5, 0.62, 1.0), name="moon")
    K.light("AREA", (-4, -11, 5), 900, (0.45, 0.6, 1.0), size=(14, 3), name="street_moonfill", target=(-4, -5, 1.2))
    bpy.data.objects["moon"].rotation_euler = (rad(55), 0, rad(-30))
    K.light("AREA", (0, -1.0, 3.3), 120, (1.0, 0.75, 0.5), size=(6, 4), name="room_fill", target=(0, 0, 0))

    # ---- characters (VIC / DET game rigs, recoloured suits, hats)
    you, cf, ag2, ag3, ag4 = (K.char(c, TAG) for c in ("DET", "VIC", "DET", "VIC", "VIC"))
    suits = {"char": K.mat("suit_char", (0.03, 0.03, 0.035), 0.75), "navy": K.mat("suit_navy", (0.02, 0.03, 0.08), 0.75),
             "brown": K.mat("suit_brown", (0.18, 0.1, 0.05), 0.85)}
    for ch, c in ((you, "char"), (cf, "brown"), (ag2, "navy"), (ag3, "char"), (ag4, "navy")):
        H.dress(ch, suits[c])
    A = {k: ch["arm"] for k, ch in (("you", you), ("cf", cf), ("ag2", ag2), ("ag3", ag3), ("ag4", ag4))}
    for k, a in A.items():
        K.pose_reset(a)
        p_stand(a)
        a.location = (0, 0, 0)
        K.upd()
        H.hat(a, M, "cap" if k == "cf" else "bowler")
    for k in ("you", "ag2", "ag3", "ag4"):  # magnifier in the right hand
        a = A[k]
        K.pose_reset(a)
        p_mag(a)
        K.upd()
        hp = K.bone_world(a, "hand_r", tail=True)
        mg = K.empty("magnifier", hp + Vector((0, -0.04, 0.09)), rot=(rad(90), 0, 0))
        K.prim("T", (0.055, 0.008), (0, 0, 0), m=M["brass"], parent=mg, name="mag_rim")
        K.prim("C", (0.052, 0.052, 0.004), (0, 0, 0), m=M["glass"], parent=mg, name="mag_lens", verts=24)
        K.prim("C", (0.009, 0.009, 0.06), (0, -0.1, 0), (rad(90), 0, 0), m=M["wood"], parent=mg, name="mag_handle", verts=8)
        K.bone_parent(mg, a, "hand_r")
        hl = K.bone_world(a, "hand_l", tail=True)
        nb = note(M, "held_note", hl + Vector((0, -0.05, 0.05)), m=M["note"])
        nb.rotation_euler = (rad(70), 0, 0)
        K.bone_parent(nb, a, "hand_l")
        if k == "you":
            K.hull(nb, red_hull, 0.004)
    hk, ag, th, isn = S("hook"), S("agent"), S("think"), S("isnt")
    rd, su, lp = S("raid"), S("suits"), S("loop")
    t_kick = W[25]["t0"] + 0.25
    H.perform(A["you"], [(0, hk[1], (1.45, -0.15), (1.5, -0.1), -20, p_mag, None, 1),
                         (ag[0], ag[1], (-9.0, -5.1, 0.12), (-2.0, -5.1, 0.12), 90, w0, w1, 1.0),
                         (th[0], th[1], (-1.7, -5.1, 0.12), (-1.7, -5.1, 0.12), 150, p_stand, None, 1),
                         (isn[0], t_kick + 0.45, (-0.85, -5.0, 0.12), (-0.85, -5.0, 0.12), 175, H.kick, None, 1),
                         (t_kick + 0.45, isn[1], (-0.85, -5.0, 0.12), (-0.6, -4.6, 0.12), 175, p_stand, None, 1),
                         (rd[0], rd[1], (0.0, -4.9), (0.1, -2.5), 180, w0, w1, 0.9),
                         (su[0], su[1], (-2.4, -1.25), (-2.4, -1.25), 0, p_mag, None, 1),
                         (lp[0], D, (1.5, -0.1), (1.45, -0.15), -20, p_mag, None, 1)])
    K.show(A["you"], spans("hook", "agent", "think", "isnt", "raid", "suits", "loop"))
    t_up = W[65]["t0"]
    H.perform(A["cf"], [(0, rd[0], (3.55, 1.0), (3.55, 1.0), -90, p_work, None, 1),
                        (rd[0], t_up, (3.55, 1.0), (3.55, 1.0), -90, p_work, None, 1),
                        (t_up, D, (3.6, 1.05), (3.65, 1.1), -100, p_up, None, 1)])
    K.show(A["cf"], [(isn[0], S("slip")[1]), rd])
    H.perform(A["ag2"], [(0, rd[0], (-0.8, -1.25), (-0.8, -1.25), 0, p_mag, None, 1),
                         (rd[0], rd[1], (-0.25, -4.6), (-1.2, -2.7), 165, w1, w0, 0.9),
                         (su[0], D, (-0.8, -1.25), (-0.8, -1.25), 0, p_mag, None, 1)])
    H.perform(A["ag3"], [(0, rd[0], (0.8, -1.25), (0.8, -1.25), 0, p_mag, None, 1),
                         (rd[0], rd[1], (0.15, -4.7), (1.2, -2.9), 195, w0, w1, 0.95),
                         (su[0], D, (0.8, -1.25), (0.8, -1.25), 0, p_mag, None, 1)])
    H.perform(A["ag4"], [(0, D, (2.4, -1.25), (2.4, -1.25), 0, p_mag, None, 1)])
    K.show(A["ag2"], spans("raid", "suits"))
    K.show(A["ag3"], spans("raid", "suits"))
    K.show(A["ag4"], spans("suits"))
    sc.frame_set(1)

    # ---- press slams + money rain (hook, raid, loop)
    pl = sh["platen"]
    slams = [hk[0] + 0.12, hk[0] + 0.95, hk[0] + 1.8, lp[0] + 0.4, lp[0] + 1.25, lp[1] - 0.25]
    pl.rotation_euler = (0, rad(-38), 0)
    pl.keyframe_insert("rotation_euler", frame=1)
    for t in slams:
        for dt, ang in ((-0.22, -38), (0.0, 0), (0.12, -6), (0.38, -38)):
            pl.rotation_euler = (0, rad(ang), 0)
            pl.keyframe_insert("rotation_euler", frame=max(1, F(t + dt)))
    rain_pts = [(RNG.uniform(0.2, 3.4), RNG.uniform(-1.2, 2.6), RNG.uniform(1.4, 2.4)) for _ in range(260)]
    rain = H.flutter("money_rain", rain_pts, M["note"], period=2.6, grav=0.8, seed=11, vel=((-0.9, -0.9, -0.2), (0.6, 0.6, 0.9)), spin=5.0)
    K.show(rain, spans("hook", "raid", "loop"))
    burst = H.flutter("press_burst", [PP + Vector((-0.5, RNG.uniform(-0.3, 0.3), RNG.uniform(0.9, 1.3))) for _ in range(90)], M["note"],
                      period=0.85, grav=2.5, seed=12, vel=((-2.6, -1.4, 0.6), (-1.0, 1.4, 2.4)), spin=9.0)
    K.show(burst, spans("hook", "loop"))

    # ---- agent shot: date tag, think bubble with red X, door kick
    dt = H.tag("WASHINGTON\n1865", Vector((-5.2, -4.55, 2.4)), 0, M, size=0.16)
    K.pop(dt, W[13]["t0"] - 0.15, ag[1])
    K.pop(bub, th[0] + 0.15, isn[0] + 0.45)
    xb = K.poly("redX", K.x_pts(1.5), 0.04, M["red"], loc=BUB + Vector((0, -0.2, 0)), rot=(rad(90), 0, 0))
    K.pop(xb, W[25]["t0"], isn[0] + 0.45)
    door = sh["door"]
    for f, ang, mode in ((1, 0, "CONSTANT"), (F(t_kick), 0, "BEZIER"), (F(t_kick + 0.25), 105, "BEZIER"), (F(rd[0]) - 1, 105, "CONSTANT"),
                         (F(rd[0]), 20, "BEZIER"), (F(rd[0] + 0.35), 110, "BEZIER")):
        door.rotation_euler = (0, 0, rad(ang))
        door.keyframe_insert("rotation_euler", frame=f)
        K.interp_at(door, f, mode)
    gs = [o for o in bpy.data.objects if o.name.startswith("hang_sheet")][:6]
    for g in gs:
        h_ = K.hull(g, green_hull, 0.01)
        K.show(h_, [(W[28]["t0"], isn[1])])

    # ---- banks: hundreds of different notes on the table + bank name tags
    pts, rots = [], []
    for i in range(340):
        pts.append(TB + Vector((RNG.uniform(-1.15, 0.85), RNG.uniform(-0.55, 0.55), 0.002 + 0.0007 * (i % 9))))
        rots.append((0, 0, RNG.uniform(0, 6.28)))
    H.scatter_cards("bank_notes", pts, rots, M["note_multi"])
    btags = bank_tags(M)
    bk = S("banks")
    for k, t in enumerate(btags):
        K.pop(t, W[34]["t0"] + 0.15 * k, bk[1])
    big = H.tag("HUNDREDS\nOF BANKS", TB + Vector((-0.2, 0.0, 0.42)), 0, M, size=0.09)
    K.pop(big, W[36]["t0"], bk[1])

    # ---- slip: stack of real notes, a fake (red) slides in and gets covered
    sl = S("slip")
    for k in range(28):
        note(M, "stack_note", STK + Vector((RNG.uniform(-0.004, 0.004), RNG.uniform(-0.003, 0.003), 0.001 + 0.0009 * k)), RNG.uniform(-3, 3))
    fake = note(M, "fake_note", STK + Vector((0.5, 0.04, 0.027)), 8)
    K.hull(fake, red_hull, 0.004)
    for t, p, rz in ((sl[0], STK + Vector((0.55, 0.06, 0.027)), 14), (W[43]["t0"] + 0.3, STK + Vector((0.0, 0.0, 0.0265)), 1)):
        fake.location, fake.rotation_euler = p, (0, 0, rad(rz))
        fake.keyframe_insert("location", frame=F(t))
        fake.keyframe_insert("rotation_euler", frame=F(t))
    for k in range(3):
        c = note(M, "cover_note", STK + Vector((0.5, -0.03, 0.028 + 0.001 * k)), -6)
        t0 = W[45]["t0"] - 0.2 + 0.18 * k
        for t, p in ((t0, STK + Vector((0.5 - 0.05 * k, -0.04, 0.028 + 0.001 * k))), (t0 + 0.35, STK + Vector((0.002 * k, 0.001, 0.028 + 0.001 * k)))):
            c.location = p
            c.keyframe_insert("location", frame=F(t))
    ft = H.tag("FAKE", STK + Vector((0.18, 0.16, 0.1)), 0, dict(M), size=0.05, ink=M["ink_red"])
    K.pop(ft, W[42]["t0"], sl[1])

    # ---- third: pie of note stacks, cyan rotation arc 1/3 -> 1/2
    tp = S("third")
    K.prim("C", (0.85, 0.85, 0.025), PIE + Vector((0, 0, 0.025)), m=M["tray"], name="pie_tray", verts=48)
    stacks = []
    for k in range(36):
        a = rad(90 - 10 * k)
        st = K.prim("B", (0.078, 0.033, 0.03), PIE + Vector((0.52 * math.cos(a), 0.52 * math.sin(a), 0.08)), (0, 0, a + rad(90)), m=M["note"],
                    name="pie_stack", smooth=False)
        stacks.append((st, k))
        for r in (0.3,):
            st2 = K.prim("B", (0.078, 0.033, 0.03), PIE + Vector((r * math.cos(a), r * math.sin(a), 0.08)), (0, 0, a + rad(90)), m=M["note"],
                         name="pie_stack", smooth=False)
            stacks.append((st2, k))
    t3, t2 = W[48]["t0"], W[51]["t0"]
    for st, k in stacks:
        if k < 18:
            h_ = K.hull(st, red_hull, 0.008)
            tk = (t3 + 0.5 * k / 12) if k < 12 else (t2 + 0.4 * (k - 12) / 6)
            K.show(h_, [(tk, tp[1])])
    segs = []
    for k in range(36):
        a = rad(90 - 10 * k - 5)
        sg = K.prim("B", (0.055, 0.018, 0.012), PIE + Vector((0.86 * math.cos(a), 0.86 * math.sin(a), 0.1)), (0, 0, a + rad(90)), m=M["cyan"],
                    name="arc_seg", smooth=False)
        if k < 18:
            tk = (t3 + 0.5 * k / 12) if k < 12 else (t2 + 0.4 * (k - 12) / 6)
            K.pop(sg, tk, tp[1], s=1.0)
        else:
            sg.hide_render = True
        segs.append(sg)
    for txt, ang, t in (("1/3", 30, t3 + 0.4), ("1/2", -45, t2 + 0.3)):
        a = rad(ang)
        lb = K.text3d(txt, 0.22, M["cyan"], PIE + Vector((1.12 * math.cos(a), 1.12 * math.sin(a), 0.12)), (0, 0, rad(0)), extrude=0.01)
        lb.data.align_y = "CENTER"
        K.pop(lb, t, tp[1])
    ctag = H.tag("COUNTERFEIT", PIE + Vector((0.0, 0.0, 0.42)), 0, M, size=0.07, ink=M["ink_red"])
    K.pop(ctag, W[58]["t0"], tp[1])

    # ---- raid: plates glow green, new force tag
    for p in sh["plates"]:
        h_ = K.hull(p, green_hull, 0.006)
        K.show(h_, [(W[67]["t0"], rd[1])])
    rt = H.tag("SECRET SERVICE\n1865", Vector((-0.2, -3.2, 2.2)), 0, M, size=0.12)
    K.pop(rt, W[61]["t0"], rd[1])

    # ---- years: wall calendar flipping 1865 -> 1901, fast-forward icon
    yr = S("years")
    cal = K.empty("calendar", (-4.96, -1.55, 1.75), rot=(0, 0, rad(90)))
    K.box(-0.3, 0.3, -0.012, 0.0, -0.42, 0.4, M["paper"], parent=cal, bevel=0.004, name="cal_pad")
    K.box(-0.3, 0.3, -0.016, -0.004, 0.3, 0.4, M["ink_red"], parent=cal, bevel=0.003, name="cal_head")
    years = ["1865", "1871", "1877", "1883", "1889", "1895", "1899", "1901"]
    n = len(years)
    for i, y in enumerate(years):
        ta = yr[0] + (yr[1] - yr[0] - 0.6) * i / (n - 1)
        tb = yr[0] + (yr[1] - yr[0] - 0.6) * (i + 1) / (n - 1) if i < n - 1 else yr[1]
        t = K.text3d(y, 0.17, M["ink"] if i < n - 1 else M["ink_red"], (0, -0.02, -0.05), (rad(90), 0, 0), parent=cal, extrude=0.002)
        t.data.align_y = "CENTER"
        K.show(t, [(ta, tb)])
        if i < n - 1:
            pg = K.empty("page", (0, -0.016, 0.3), parent=cal)
            K.box(-0.29, 0.29, -0.002, 0.002, -0.7, 0.0, M["paper"], parent=pg, bevel=0, name="flip_page")
            for f, ang in ((F(tb) - 3, 0), (F(tb) + 1, -160)):
                pg.rotation_euler = (rad(ang), 0, 0)
                pg.keyframe_insert("rotation_euler", frame=f)
            K.show(pg, [(tb - 0.12, tb + 0.1)])
    ff = H.rewind_icon(M["cyan"], Vector((-4.9, -0.85, 1.95)), 90, s=0.18)
    K.pop(ff, yr[0] + 0.1, yr[1])

    # ---- news: spinning newspaper (no image of violence)
    nw = S("news")
    npap = K.empty("newspaper", (0, -1.9, 1.6))
    K.box(-0.3, 0.3, -0.004, 0.004, -0.43, 0.43, M["paper"], parent=npap, bevel=0.002, name="paper_sheet")
    for txt, z, sz, m in (("THE EVENING LEDGER", 0.33, 0.06, M["ink"]), ("PRESIDENT", 0.17, 0.085, M["ink"]), ("McKINLEY SHOT", 0.07, 0.075, M["ink_red"]),
                          ("BUFFALO, N.Y.  SEPT. 6, 1901", -0.03, 0.03, M["ink"])):
        tt = K.text3d(txt, sz, m, (0, -0.006, z), (rad(90), 0, 0), parent=npap, extrude=0.001)
        tt.data.align_y = "CENTER"
    K.box(-0.28, 0.28, -0.006, -0.004, 0.27, 0.275, M["ink"], parent=npap, bevel=0, name="rule")
    for c in range(3):
        for r in range(9):
            K.box(-0.27 + c * 0.19, -0.27 + c * 0.19 + 0.16, -0.0055, -0.0045, -0.08 - r * 0.035, -0.07 - r * 0.035, M["ink_grey"] if "ink_grey" in M
                  else K.mat("ink_grey", (0.35, 0.34, 0.32), 0.8), parent=npap, bevel=0, name="col_text")
    t_land = W[80]["t0"]
    for t, p, rot, s in ((nw[0], Vector((0.4, 2.5, 2.0)), -1260, 0.25), (t_land, Vector((0, -1.95, 1.6)), 0, 1.0), (nw[1], Vector((0.02, -2.05, 1.6)), 4, 1.04)):
        npap.location, npap.rotation_euler, npap.scale = p, (0, rad(rot), 0), (s, s, s)
        for path in ("location", "rotation_euler", "scale"):
            npap.keyframe_insert(path, frame=F(t))
    K.show(npap, [nw])

    # ---- suits: money cops tag
    mc = H.tag("MONEY COPS", Vector((0.0, -1.95, 2.18)), 0, M, size=0.13)
    K.pop(mc, W[90]["t0"], su[1])

    # ---- press key light (hook / loop macro) + cyan rim
    pbk = PP + Vector((-0.38, 0.0, 1.08))
    K.light("SPOT", pbk + Vector((-1.2, -1.6, 1.5)), 260, (1.0, 0.72, 0.42), size=0.15, name="press_key", target=pbk, spot=45)
    K.light("SPOT", pbk + Vector((0.6, 1.4, 0.9)), 180, (0.3, 0.75, 1.0), size=0.1, name="press_rim", target=pbk, spot=50)
    # ---- extra light on people
    K.light("AREA", (-1.5, -4.0, 2.6), 160, (1.0, 0.82, 0.62), size=1.5, name="key_people", target=(0, -1.3, 1.4))
    K.light("SPOT", (0.5, 2.5, 2.9), 300, (0.3, 0.55, 1.0), size=0.1, name="rim_people", target=(0, -1.3, 1.6), spot=60)

    # ---------------------------------------------------------------- cameras
    sc.frame_set(1)
    hl0 = K.bone_world(A["you"], "hand_l", tail=True)
    face = K.bone_world(A["you"], "head") + Vector((0, 0, 0.08))
    a, b = hk  # HOOK: macro on the red-outlined fake in your hand inside the money rain -> arc to the magnifier face -> wide room
    K.cam_shot("hook", a, b, [(0.0, hl0 + Vector((-0.32, -0.38, 0.08)), hl0 + Vector((0.02, 0.0, 0.0))),
                              (0.4, face + Vector((0.45, -0.95, -0.05)), face + Vector((0, 0, -0.05))),
                              (0.7, Vector((-0.6, -2.7, 2.1)), Vector((1.6, -0.1, 1.45))),
                              (1.0, Vector((-1.4, -2.3, 1.75)), Vector((1.5, -0.1, 1.55)))],
               lens=[(0.0, 50), (0.4, 45), (0.7, 28), (1.0, 32)], fstop=2.8,
               focus=[(0.0, hl0), (0.4, face), (0.75, Vector((1.5, -0.15, 1.5)))], noise=1.1, shake=(hk[0] + 0.95,))
    a, b = ag  # low-angle tracking with the agent on the street, dome far behind
    K.cam_shot("agent", a, b, [(0.0, Vector((-4.6, -7.6, 0.45)), Vector((-8.0, -5.0, 1.6))),
                               (1.0, Vector((0.2, -7.4, 0.6)), Vector((-2.6, -5.0, 1.9)))], lens=(22, 26), fstop=2.8,
               focus=[(0.0, Vector((-8.4, -5.1, 1.6))), (1.0, Vector((-2.4, -5.1, 1.65)))], whip_in=-75, noise=1.2)
    a, b = th
    K.cam_shot("think", a, b, [(0.0, Vector((0.6, -9.2, 1.2)), BUB + Vector((-0.4, 0, -1.0))),
                               (1.0, Vector((-1.4, -7.4, 2.85)), BUB)], lens=(26, 30), fstop=4.0,
               focus=[(0.0, Vector((-1.7, -5.1, 1.7))), (0.55, BUB)], whip_in=70, noise=1.0)
    a, b = isn  # red X on the bubble, whip to the door, fly through it into the shop
    u_k = (t_kick - a) / (b - a)
    K.cam_shot("isnt", a, b, [(0.0, Vector((-1.45, -7.3, 2.8)), BUB),
                              (max(0.15, u_k - 0.12), Vector((-0.2, -7.0, 1.7)), Vector((0, -4.1, 1.3))),
                              (min(0.75, u_k + 0.3), Vector((0.05, -4.6, 1.55)), Vector((0.4, 0, 1.5))),
                              (1.0, Vector((0.5, -1.7, 1.7)), Vector((2.2, 1.0, 1.4)))], lens=(26, 22), fstop=4.0,
               focus=[(0.0, BUB), (u_k, Vector((0, -4.1, 1.2))), (1.0, PP + Vector((-0.4, 0, 1.2)))], noise=1.1)
    a, b = bk  # fast low sweep over hundreds of different notes
    K.cam_shot("banks", a, b, [(0.0, TB + Vector((-1.75, -0.75, 0.3)), TB + Vector((-0.6, 0.05, 0.0))),
                               (1.0, TB + Vector((1.25, -0.7, 0.42)), TB + Vector((0.2, 0.1, 0.02)))], lens=(26, 30), fstop=2.8,
               focus=[(0.0, TB + Vector((-0.7, 0, 0))), (1.0, TB + Vector((0.2, 0, 0)))], whip_in=80, noise=1.0)
    a, b = sl  # macro: follow the fake into the stack
    K.cam_shot("slip", a, b, [(0.0, STK + Vector((0.42, -0.42, 0.14)), STK + Vector((0.4, 0.05, 0.02))),
                              (0.6, STK + Vector((0.12, -0.38, 0.1)), STK + Vector((0.02, 0.0, 0.02))),
                              (1.0, STK + Vector((-0.12, -0.33, 0.14)), STK + Vector((0.0, 0.0, 0.02)))], lens=(55, 70), fstop=2.2,
               focus=[(0.0, STK + Vector((0.5, 0.05, 0.03))), (0.6, STK + Vector((0, 0, 0.03)))], whip_in=-75, noise=0.6)
    a, b = tp  # high-angle orbit over the pie
    keys = []
    for u, ang, h in ((0.0, -130, 2.2), (0.5, -95, 2.45), (1.0, -55, 2.25)):
        keys.append((u, PIE + Vector((1.55 * math.cos(rad(ang)), 1.55 * math.sin(rad(ang)), h)), PIE + Vector((0, 0, 0.1))))
    K.cam_shot("third", a, b, keys, lens=(26, 30), fstop=4.0, focus=PIE, whip_in=75, noise=0.8)
    a, b = rd  # over the counterfeiter's shoulder: agents burst in
    K.cam_shot("raid", a, b, [(0.0, Vector((4.45, 1.75, 1.8)), Vector((0.0, -3.6, 1.35))),
                              (1.0, Vector((4.0, 1.3, 1.62)), Vector((0.2, -2.6, 1.4)))], lens=(26, 34), fstop=2.8,
               focus=[(0.0, Vector((0, -4.2, 1.5))), (0.6, Vector((0.1, -2.7, 1.6)))], whip_in=-80, noise=1.3, shake=(rd[0] + 0.25,))
    a, b = yr  # push to the calendar flipping 1865 -> 1901
    K.cam_shot("years", a, b, [(0.0, Vector((-2.4, -0.4, 1.55)), Vector((-4.96, -1.55, 1.8))),
                               (1.0, Vector((-3.85, -1.1, 1.72)), Vector((-4.96, -1.55, 1.75)))], lens=(28, 40), fstop=2.8,
               focus=Vector((-4.95, -1.55, 1.75)), whip_in=80, noise=0.8)
    a, b = nw  # newspaper spins in and lands in front of the lens
    K.cam_shot("news", a, b, [(0.0, Vector((0.25, -3.3, 1.75)), Vector((0.2, 0.0, 1.7))),
                              (1.0, Vector((-0.05, -3.05, 1.62)), Vector((0, -1.95, 1.6)))], lens=(32, 34), fstop=2.8,
               focus=[(0.0, Vector((0.3, 1.0, 1.8))), (0.4, Vector((0, -1.95, 1.6)))], whip_in=-75, noise=0.6)
    a, b = su  # lateral dolly along the row of agents in dark suits
    K.cam_shot("suits", a, b, [(0.0, Vector((-3.7, -3.45, 1.5)), Vector((-2.6, -1.25, 1.55))),
                               (1.0, Vector((3.4, -3.35, 1.6)), Vector((2.3, -1.25, 1.55)))], lens=(30, 32), fstop=2.8,
               focus=[(0.0, Vector((-2.4, -1.3, 1.6))), (0.5, Vector((0, -1.3, 1.6))), (1.0, Vector((2.4, -1.3, 1.6)))], whip_in=80, noise=1.0)
    a, b = lp  # LOOP: back to the press macro = frame 0
    K.cam_shot("loop", a, b, [(0.0, Vector((-1.4, -2.3, 1.75)), Vector((1.5, -0.1, 1.55))),
                              (0.5, face + Vector((0.45, -0.95, -0.05)), face + Vector((0, 0, -0.05))),
                              (1.0, hl0 + Vector((-0.32, -0.38, 0.08)), hl0 + Vector((0.02, 0.0, 0.0)))],
               lens=[(0.0, 32), (0.5, 45), (1.0, 50)], fstop=2.8,
               focus=[(0.0, Vector((1.5, -0.15, 1.6))), (0.5, face), (0.9, hl0)], whip_in=-75, noise=1.1, shake=(lp[0] + 0.4,))

    cap = K.captions_ref(sc, W, D, proj.get("hook_text", "NOT BUILT TO\nGUARD PRESIDENTS"), ("NOT", "GUARD"), 3.0)
    K.compositor(sc, cap)
    print(f"BUILD_OK objects={len(bpy.data.objects)} frames={sc.frame_end} D={D} shots={len(K.G['shots'])}")
