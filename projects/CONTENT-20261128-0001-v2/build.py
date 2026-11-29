"""CONTENT-20261128-0001 v2 "The Stopped Clock" - rebuilt to CLAUDE.md Section 14.

MIDNIGHT STEEL palette (steel-blue base, amber practicals, red/green neon annotations), a fully dressed
corner office + hallway (Poly Haven CC0 models), MPFB humans (kit release), 19 moving shots on their own
CAM_RIG_<shot> cameras (markers switch cameras; whip pans / crash zooms / push-throughs hide the cuts),
30 fps. Narration audio and word timings are the locked v1 take.
"""
import json
import math
import os
import sys

import bpy
from mathutils import Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "kit"))
sys.path.insert(0, os.path.join(ROOT, "scripts"))
import polyhaven as ph  # noqa: E402
import povkit as K  # noqa: E402
import timeline as tl  # noqa: E402

rad, F = math.radians, K.F
TAG = "kit-chars-v3"
DC = -1.10                      # door centre x (opening x -1.55..-0.65, height 2.1)
CLK = Vector((1.25, 0.0, 1.95))  # clock centre on the inside face of the front wall, facing +y
VC = Vector((0.95, 3.45, 0.0))   # victim armchair
DOORWAY = Vector((DC, -0.42, 0))
RECEP = Vector((0.5, -1.45, 0))
HERO = Vector((0.2, -1.55, 0))
GHOST = Vector((1.1, 0.75, 0))
FACE_DOOR = -127.7               # rot z for the assistant at reception looking at the door
CLUE = {"key", "pocket", "hallway", "inside", "clock", "nineten", "ten", "nine", "know"}
DANGER = {"dead", "locked", "gunshot"}
EMPH = {"never", "nobody", "only"}


def S(name):
    return G_S[name]


# ---------------------------------------------------------------- materials
def materials():
    M = {}
    M["wall"] = K.phmat("painted_plaster_wall", 0.6, tint=(0.26, 0.34, 0.52))
    M["wall_h"] = K.phmat("painted_plaster_wall", 0.6, tint=(0.32, 0.4, 0.56))
    M["floor"] = K.phmat("herringbone_parquet", 0.5, tint=(0.55, 0.44, 0.36))
    M["walnut"] = K.phmat("american_walnut_veneer", 1.0)
    M["wains"] = K.mat("wainscot", (0.035, 0.06, 0.13), 0.42, coat=0.3)
    M["trim"] = K.mat("trim", (0.72, 0.74, 0.78), 0.35)
    M["ceil"] = K.mat("ceiling", (0.07, 0.08, 0.11), 0.8)
    M["brass"] = K.mat("brass", (0.95, 0.68, 0.32), 0.25, 1.0)
    M["gold"] = K.mat("gold", (1.0, 0.74, 0.28), 0.18, 1.0)
    M["black"] = K.mat("blackmetal", (0.02, 0.02, 0.025), 0.3, 0.6)
    M["leather"] = K.mat("wallet_leather", (0.03, 0.025, 0.022), 0.45, coat=0.4)
    M["glove"] = K.mat("glove_leather", (0.02, 0.018, 0.017), 0.35, coat=0.5)
    M["cream"] = K.mat("clockface", (0.74, 0.72, 0.66), 0.55)
    M["ink"] = K.mat("ink", (0.03, 0.03, 0.035), 0.5)
    M["red"] = K.mat("redhand", (0.8, 0.02, 0.02), 0.4)
    M["slat"] = K.mat("blinds", (0.78, 0.78, 0.8), 0.5)
    M["glass"] = K.mat("sweat", (0.9, 0.95, 1.0), 0.02, trans=1.0)
    M["neonG"] = K.emis("neonG", (0.08, 1.0, 0.25), 8.0)
    M["neonR"] = K.emis("neonR", (1.0, 0.04, 0.02), 9.0)
    M["hullG"] = K.fx("hullG", (0.08, 1.0, 0.25), 9.0, "hull")
    M["hullR"] = K.fx("hullR", (1.0, 0.04, 0.02), 10.0, "hull")
    M["hullG_clk"] = K.fx("hullG_clk", (0.08, 1.0, 0.25), 9.0, "hull")
    M["ghost"] = K.fx("ghost", (0.35, 0.85, 1.0), 5.0, "ghost", blend=0.6)
    M["ring"] = K.fx("pulse", (1.0, 0.9, 0.6), 7.0, "flat", alpha=1.0)
    return M


def rug_mat(name, a, b, c):
    """Patterned rug: diamond field + border band, procedural."""
    m, nt, out = K._nodes(name)
    bs = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bs.inputs["Roughness"].default_value = 0.95
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Rotation"].default_value = (0, 0, rad(45))
    mp.inputs["Scale"].default_value = (9, 9, 9)
    ck = nt.nodes.new("ShaderNodeTexChecker")
    ck.inputs["Color1"].default_value, ck.inputs["Color2"].default_value = (*a, 1), (*b, 1)
    nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
    nt.links.new(mp.outputs["Vector"], ck.inputs["Vector"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    mx = None
    for ax in ("X", "Y"):
        d = nt.nodes.new("ShaderNodeMath")
        d.operation = "PINGPONG"
        d.inputs[1].default_value = 0.5
        nt.links.new(sep.outputs[ax], d.inputs[0])
        if mx is None:
            mx = d
        else:
            mn = nt.nodes.new("ShaderNodeMath")
            mn.operation = "MINIMUM"
            nt.links.new(mx.outputs[0], mn.inputs[0])
            nt.links.new(d.outputs[0], mn.inputs[1])
            mx = mn
    band = nt.nodes.new("ShaderNodeMath")
    band.operation = "LESS_THAN"
    band.inputs[1].default_value = 0.08
    nt.links.new(mx.outputs[0], band.inputs[0])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(band.outputs[0], mix.inputs["Factor"])
    nt.links.new(ck.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = (*c, 1)
    nt.links.new(mix.outputs[2], bs.inputs["Base Color"])
    nt.links.new(bs.outputs[0], out.inputs["Surface"])
    return m


def city_mat():
    m, nt, out = K._nodes("city")
    em = nt.nodes.new("ShaderNodeEmission")
    br = nt.nodes.new("ShaderNodeTexBrick")
    br.inputs["Scale"].default_value = 14
    br.inputs["Color1"].default_value = (1.0, 0.72, 0.38, 1)
    br.inputs["Color2"].default_value = (0.02, 0.04, 0.09, 1)
    br.inputs["Mortar"].default_value = (0.01, 0.015, 0.04, 1)
    br.inputs["Mortar Size"].default_value = 0.04
    br.offset_frequency, br.squash = 1, 0.6
    em.inputs["Strength"].default_value = 1.6
    nt.links.new(br.outputs["Color"], em.inputs["Color"])
    nt.links.new(em.outputs[0], out.inputs["Surface"])
    return m


# ---------------------------------------------------------------- set
def build_set(M):
    E = {}
    B = K.box
    H, T = 2.7, 0.15
    # floors / ceilings
    B(-2.6, 2.6, 0, 5.2, -0.05, 0, M["floor"], name="floor_office")
    B(-4.4, 3.4, -2.6, -T, -0.05, 0, M["floor"], name="floor_hall")
    E["ceil"] = [B(-2.6, 2.6, -0.0, 5.2, H, H + 0.05, M["ceil"], name="ceil_office"),
                 B(-4.4, 3.4, -2.6, -T, H, H + 0.05, M["ceil"], name="ceil_hall")]
    # office walls (front wall has the door opening)
    for x0, x1 in ((-2.6, -1.55), (-0.65, 2.6)):
        B(x0, x1, -T, 0, 0, H, M["wall"], name="frontwall")
    B(-1.55, -0.65, -T, 0, 2.1, H, M["wall"], name="lintel")
    B(-2.75, -2.6, -T, 5.35, 0, H, M["wall"], name="wall_l")
    B(2.6, 2.75, -T, 5.35, 0, H, M["wall"], name="wall_r")
    for x0, x1 in ((-2.6, -0.95), (0.95, 2.6)):
        B(x0, x1, 5.2, 5.35, 0, H, M["wall"], name="backwall")
    B(-0.95, 0.95, 5.2, 5.35, 0, 0.85, M["wall"], name="sill_wall")
    B(-0.95, 0.95, 5.2, 5.35, 2.35, H, M["wall"], name="head_wall")
    # hallway walls
    B(-4.4, 3.4, -2.75, -2.6, 0, H, M["wall_h"], name="hall_far")
    B(-4.55, -4.4, -2.75, 0, 0, H, M["wall_h"], name="hall_l")
    B(3.4, 3.55, -2.75, 0, 0, H, M["wall_h"], name="hall_r")
    # wainscot + chair rail + baseboards + crown (office), baseboards (hall)
    for (x0, x1, y0, y1) in ((-2.6, -1.55, 0, 0.02), (-0.65, 2.6, 0, 0.02), (-2.6, -2.58, 0, 5.2), (2.58, 2.6, 0, 5.2),
                             (-2.6, -0.95, 5.18, 5.2), (0.95, 2.6, 5.18, 5.2)):
        B(x0, x1, y0, y1, 0, 0.92, M["wains"], name="wainscot")
        B(x0 - 0.01, x1 + 0.01, y0 - 0.01, y1 + 0.01, 0.92, 0.96, M["trim"], name="rail")
        B(x0 - 0.012, x1 + 0.012, y0 - 0.012, y1 + 0.012, 0, 0.12, M["trim"], name="base")
        B(x0 - 0.02, x1 + 0.02, y0 - 0.02, y1 + 0.02, H - 0.1, H, M["trim"], name="crown")
    for (x0, x1, y0, y1) in ((-4.4, 3.4, -2.6, -2.585), (-4.4, -1.55, -0.165, -0.15), (-0.65, 3.4, -0.165, -0.15)):
        B(x0, x1, y0, y1, 0, 0.12, M["trim"], name="base_h")
    # door casing (both faces) + strike plate
    for y0, y1 in ((-T - 0.02, -T), (0, 0.02)):
        B(-1.64, -1.55, y0, y1, 0, 2.18, M["trim"], name="casing")
        B(-0.65, -0.56, y0, y1, 0, 2.18, M["trim"], name="casing")
        B(-1.64, -0.56, y0, y1, 2.1, 2.2, M["trim"], name="casing")
    B(-0.655, -0.65, -0.11, -0.04, 1.06, 1.18, M["brass"], name="strike", bevel=0.001)
    # door on a hinge (opens into the office)
    hinge = K.empty("HINGE", (-1.55, -0.075, 0))
    door = K.empty("DOOR", parent=hinge)
    B(0.005, 0.895, -0.022, 0.022, 0.0, 2.09, M["walnut"], parent=door, name="door_slab")
    for sy in (-1, 1):
        for z0, z1 in ((0.15, 0.95), (1.2, 1.95)):
            B(0.12, 0.78, sy * 0.022, sy * 0.03, z0, z1, M["walnut"], parent=door, name="door_panel")
        # lever + rose, deadbolt
        K.prim("C", (0.03, 0.03, 0.006), (0.82, sy * 0.028, 1.0), (rad(90), 0, 0), M["brass"], door)
        K.box(0.73, 0.83, sy * 0.032 - 0.008, sy * 0.032 + 0.008, 0.99, 1.01, M["brass"], door, 0.004, "lever")
        K.prim("C", (0.027, 0.027, 0.008), (0.82, sy * 0.028, 1.12), (rad(90), 0, 0), M["brass"], door)
    K.box(0.814, 0.826, -0.0375, -0.0355, 1.105, 1.135, M["ink"], door, 0.0, "keyway")
    K.box(0.805, 0.835, 0.034, 0.044, 1.112, 1.128, M["brass"], door, 0.002, "thumbturn")
    E["hinge"] = hinge
    # window + blinds + city
    B(-0.95, 0.95, 5.2, 5.28, 0.82, 0.86, M["trim"], name="sill")
    for x in (-0.95, 0.0, 0.95):
        B(x - 0.03, x + 0.03, 5.22, 5.3, 0.85, 2.35, M["trim"], name="mullion")
    for i in range(20):
        z = 0.9 + i * 0.072
        K.box(-0.92, 0.92, 5.24, 5.25, z, z + 0.045, M["slat"], bevel=0.0, name="slat").rotation_euler = (rad(-35), 0, 0)
    city = K.prim("B", (4, 0.01, 2), (0, 7.5, 1.6), m=city_mat(), name="city")
    city.visible_shadow = False
    # rugs
    K.box(-1.3, 2.1, 1.6, 4.4, 0, 0.012, rug_mat("rug_o", (0.04, 0.06, 0.14), (0.3, 0.2, 0.1), (0.5, 0.4, 0.26)), bevel=0.004)
    K.box(-3.6, 2.8, -1.75, -0.75, 0, 0.01, rug_mat("rug_h", (0.22, 0.05, 0.04), (0.05, 0.06, 0.12), (0.45, 0.36, 0.22)), bevel=0.004)
    # executive desk (modeled, bevelled)
    desk = K.empty("DESK", (0.0, 4.0, 0))
    B(-0.85, 0.85, -0.4, 0.4, 0.72, 0.76, M["walnut"], desk, 0.008, "desktop")
    for sx in (-1, 1):
        B(sx * 0.85 - (0.45 if sx > 0 else 0), sx * 0.85 + (0.45 if sx < 0 else 0), -0.37, 0.37, 0.0, 0.72,
          M["walnut"], desk, 0.008, "pedestal")
        for k in range(3):
            z = 0.08 + k * 0.21
            x0 = sx * 0.85 - (0.42 if sx > 0 else -0.03)
            B(x0, x0 + 0.39, -0.385, -0.37, z, z + 0.18, M["walnut"], desk, 0.006, "drawer")
            K.box(x0 + 0.15, x0 + 0.24, -0.4, -0.385, z + 0.08, z + 0.1, M["brass"], desk, 0.003, "pull")
    B(-0.4, 0.4, 0.33, 0.36, 0.1, 0.72, M["walnut"], desk, 0.006, "modesty")
    # reception desk (hallway)
    rd = K.empty("RECEPTION", (0.9, -2.15, 0))
    B(-0.75, 0.75, -0.4, 0.3, 0.0, 0.74, M["walnut"], rd, 0.008, "recep_body")
    B(-0.8, 0.8, -0.45, 0.34, 0.74, 0.78, K.mat("recep_top", (0.85, 0.85, 0.88), 0.25), rd, 0.008, "recep_top")
    # fog volume (light shafts)
    vm, nt, out = K._nodes("fog")
    pv = nt.nodes.new("ShaderNodeVolumePrincipled")
    pv.inputs["Density"].default_value = 0.0012
    pv.inputs["Anisotropy"].default_value = 0.6
    pv.inputs["Color"].default_value = (0.75, 0.82, 1.0, 1)
    nt.links.new(pv.outputs[0], out.inputs["Volume"])
    fog = K.prim("B", (4.1, 4.1, 1.38), (-0.5, 1.35, 1.37), m=vm, name="fog")
    fog.visible_shadow = False
    E["fog"] = fog
    return E


def dress():
    """Poly Haven CC0 props: >= 30 per room set, three depth layers."""
    P = K.put
    tops = {}
    # office - desk zone
    P("desk_lamp_arm_01", (-0.55, 4.18, 0.76), rotz=200, height=0.55)
    P("classic_laptop", (0.2, 4.05, 0.76), rotz=180, width=0.34)
    P("office_notepads", (0.55, 3.78, 0.76), rotz=15, width=0.2)
    P("binder_notebook", (-0.25, 3.8, 0.76), rotz=-10, width=0.24)
    P("standing_picture_frame_01", (-0.65, 3.85, 0.76), rotz=160, height=0.2)
    P("brass_vase_01", (0.7, 4.25, 0.76), height=0.13)
    P("ArmChair_01", (VC.x, VC.y + 0.05, 0), rotz=-30, height=0.95)
    P("modern_arm_chair_01", (-0.75, 3.05, 0), rotz=165, height=0.85)
    P("metal_trash_can", (-1.05, 4.45, 0), height=0.35)
    P("vintage_suitcase", (1.75, 4.2, 0), rotz=75, height=0.45)
    # office - walls and corners
    for y in (2.7, 3.95):
        P("wooden_display_shelves_01", (-2.42, y, 0), rotz=90, height=2.05)
    P("book_encyclopedia_set_01", (-2.4, 2.7, 0.0), rotz=90, width=0.5)
    P("decorative_book_set_01", (-2.4, 3.95, 0.0), rotz=90, width=0.4)
    cab = P("drawer_cabinet", (-2.3, 1.15, 0), rotz=90, height=1.05)
    P("marble_bust_01", (-2.3, 1.05, 1.05), rotz=90, height=0.36)
    P("decorative_book_set_01", (-2.3, 1.4, 1.05), rotz=90, width=0.3)
    P("pachira_aquatica_01", (-2.15, 4.8, 0), height=1.7)
    P("potted_plant_02", (-2.2, 0.45, 0), height=1.2)
    P("sofa_02", (2.3, 2.0, 0), rotz=-90, width=2.0)
    P("throw_pillows_01", (2.3, 1.6, 0.45), rotz=-90, width=0.5)
    P("CoffeeTable_01", (1.45, 2.0, 0), rotz=90, height=0.42)
    P("chess_set", (1.45, 2.15, 0.42), rotz=20, width=0.32)
    P("tea_set_01", (1.4, 1.75, 0.42), width=0.3)
    P("side_table_01", (2.3, 0.75, 0), height=0.6)
    P("calathea_orbifolia_01", (2.3, 0.75, 0.6), height=0.5)
    P("horse_statue_01", (-2.3, 0.75, 1.05), rotz=90, height=0.28)
    P("hanging_picture_frame_01", (-1.75, 5.2, 1.45), anchor="back", width=0.8)
    P("hanging_picture_frame_02", (1.75, 5.2, 1.45), anchor="back", width=0.7)
    P("hanging_picture_frame_03", (2.6, 2.0, 1.55), rotz=-90, anchor="back", width=1.0)
    P("fancy_picture_frame_01", (-2.6, 1.2, 1.75), rotz=90, anchor="back", width=0.55)
    for x in (-1.3, 1.3):
        P("industrial_wall_sconce", (x, 5.2, 1.85), anchor="back", height=0.32)
    E_ceiling = [P("modern_ceiling_lamp_01", (0.3, 2.9, 2.7), anchor="top", height=0.5)]
    # hallway
    P("WoodenChair_01", (0.9, -1.6, 0), height=0.9)
    P("classic_laptop", (0.75, -2.15, 0.78), width=0.32)
    P("potted_plant_04", (2.85, -2.25, 0), height=1.25)
    P("painted_wooden_bench", (-3.1, -2.3, 0), rotz=180, width=1.4)
    P("potted_plant_01", (-4.05, -2.3, 0), height=1.0)
    P("hanging_picture_frame_02", (-2.0, -2.6, 1.6), rotz=180, anchor="back", width=0.8)
    P("hanging_picture_frame_01", (2.1, -2.6, 1.6), rotz=180, anchor="back", width=0.7)
    for x in (-1.0, 3.0):
        P("industrial_wall_sconce", (x, -2.6, 1.95), rotz=180, anchor="back", height=0.32)
    P("korean_fire_extinguisher_01", (-2.4, -0.32, 0), height=0.55)
    P("fire_alarm", (-2.3, -0.15, 1.45), anchor="back", height=0.12)
    E_ceiling.append(P("security_camera_01", (3.15, -0.4, 2.7), rotz=-140, anchor="top", height=0.22))
    P("metal_trash_can", (1.85, -2.35, 0), height=0.35)
    print("PROPS", len(K.G.get("props", [])))
    return E_ceiling


# ---------------------------------------------------------------- hero props
def build_clock(M):
    root = K.empty("CLOCK", CLK + Vector((0, 0.012, 0)), rot=(rad(90), 0, rad(180)))
    K.prim("C", (0.25, 0.25, 0.022), (0, 0, 0.022), m=M["black"], parent=root, name="clk_back")
    K.prim("T", (0.25, 0.022), (0, 0, 0.045), m=M["brass"], parent=root, name="clk_bezel")
    K.prim("C", (0.235, 0.235, 0.004), (0, 0, 0.046), m=M["cream"], parent=root, name="clk_face")
    for i in range(60):
        big = i % 5 == 0
        a = rad(i * 6)
        t = K.box(-0.003 if big else -0.0012, 0.003 if big else 0.0012, 0.205 if big else 0.215, 0.228, 0.05, 0.0515,
                  M["ink"], bevel=0.0, name="tick")
        t.parent, t.rotation_euler = root, (0, 0, -a)
    for n in range(1, 13):
        a = rad(n * 30)
        K.text3d(str(n), 0.042, M["ink"], (math.sin(a) * 0.172, math.cos(a) * 0.172, 0.051), parent=root, extrude=0.0008)
    hands = {}
    for nm, ln, w, deg, m in (("hour", 0.12, 0.011, -275, M["ink"]), ("minute", 0.185, 0.0075, -60, M["ink"]),
                              ("second", 0.2, 0.0022, -330, M["red"])):
        piv = K.empty(f"clk_{nm}", (0, 0, 0.054 + 0.003 * len(hands)), root, (0, 0, rad(deg)))
        K.poly(f"hand_{nm}", [(-w, -0.03), (w, -0.03), (w * 0.8, ln - 0.02), (0, ln), (-w * 0.8, ln - 0.02)], 0.002, m, parent=piv)
        hands[nm] = piv
    K.prim("C", (0.009, 0.009, 0.004), (0, 0, 0.064), m=M["brass"], parent=root)
    # second hand ticks, then stops on 12 with a red flash (0.2 s)
    sh = hands["second"]
    for i, f in enumerate((1, 3, 4, 6, 7)):
        sh.rotation_euler = (0, 0, rad(-342 - 6 * min(i, 3)) if i < 4 else rad(-360))
        sh.keyframe_insert("rotation_euler", index=2, frame=f)
    K.interp_at(sh, 1, "CONSTANT")
    flash = K.prim("T", (0.262, 0.012), (0, 0, 0.05), m=K.fx("clkflash", (1, 0.05, 0.03), 14.0, "flat", alpha=1.0), parent=root)
    m = flash.data.materials[0]
    K.vis(m, [(1, 0.0), (6, 0.0), (7, 1.0), (14, 0.0), (F(20.06) + 4, 0.0), (F(20.06) + 5, 1.0), (F(20.06) + 14, 0.2)])
    return root


def build_badge(M, parent):
    """Black leather wallet: ID card left, gold shield badge right (right panel flips open)."""
    w = K.empty("WALLET", parent=parent)
    K.box(-0.088, 0.0, -0.058, 0.058, -0.004, 0.0, M["leather"], w, 0.003, "w_left")
    K.box(-0.08, -0.008, -0.05, 0.05, 0.0, 0.0015, K.mat("idcard", (0.88, 0.9, 0.93), 0.4), w, 0.002, "id")
    K.box(-0.075, -0.04, -0.03, 0.02, 0.0015, 0.002, K.mat("photo", (0.35, 0.38, 0.45), 0.6), w, 0.0, "photo")
    K.box(-0.08, -0.008, 0.03, 0.045, 0.0015, 0.0022, K.mat("idband", (0.08, 0.2, 0.6), 0.4), w, 0.0, "band")
    for i in range(3):
        K.box(-0.035, -0.015, -0.02 + i * 0.012, -0.015 + i * 0.012, 0.0015, 0.0021, M["ink"], w, 0.0, "line")
    flap = K.empty("FLAP", parent=w)
    K.box(0.0, 0.088, -0.058, 0.058, -0.004, 0.0, M["leather"], flap, 0.003, "w_right")
    shield = [(0, 0.05), (0.022, 0.043), (0.038, 0.046), (0.04, 0.02), (0.034, -0.012), (0.018, -0.036), (0, -0.048),
              (-0.018, -0.036), (-0.034, -0.012), (-0.04, 0.02), (-0.038, 0.046), (-0.022, 0.043)]
    b = K.poly("badge", shield, 0.004, M["gold"], loc=(0.044, 0.002, 0.0), parent=flap, bevel=0.0015)
    K.poly("badge_star", K.star_pts(7, 0.019, 0.011), 0.002, M["gold"], loc=(0.044, -0.002, 0.004), parent=flap, bevel=0.0007)
    K.prim("C", (0.008, 0.008, 0.0012), (0.044, -0.002, 0.0062), m=K.mat("enamel", (0.03, 0.08, 0.35), 0.2, coat=1), parent=flap)
    K.hull(b, M["hullG"], 0.0025)
    return w, flap


def build_key(M):
    k = K.empty("KEY")
    K.prim("T", (0.011, 0.0032), (0, 0.062, 0), m=M["brass"], parent=k)
    K.box(-0.006, 0.006, 0.042, 0.052, -0.0025, 0.0025, M["brass"], k, 0.001, "key_head")
    K.box(-0.0035, 0.0035, 0.0, 0.043, -0.0016, 0.0016, M["brass"], k, 0.0006, "key_shaft")
    for i, h in enumerate((0.004, 0.0065, 0.003, 0.0055, 0.0045)):
        K.box(-0.0035 - h, -0.0035, 0.004 + i * 0.0075, 0.0095 + i * 0.0075, -0.0016, 0.0016, M["brass"], k, 0.0004, "tooth")
    for o in k.children:
        if o.type == "MESH":
            K.hull(o, M["hullG"], 0.0016)
    return k


def build_phone(M):
    p = K.empty("PHONE")
    K.box(-0.036, 0.036, -0.075, 0.075, -0.004, 0.004, K.mat("phonebody", (0.02, 0.02, 0.025), 0.2, coat=1), p, 0.004, "phone")
    scr = K.mat("phonescr", (0.0, 0.0, 0.0), 0.2)
    K.box(-0.033, 0.033, -0.071, 0.071, 0.004, 0.0045, K.emis("scr_bg", (0.04, 0.06, 0.12), 1.5), p, 0.0, "screen")
    white = K.emis("scr_w", (1, 1, 1), 3.0)
    K.text3d("CALLING", 0.0085, white, (0, 0.045, 0.0047), parent=p)
    K.text3d("911", 0.02, white, (0, 0.022, 0.0047), parent=p)
    btn = K.prim("C", (0.011, 0.011, 0.0004), (0, -0.05, 0.0048), m=K.emis("scr_g", (0.1, 1, 0.3), 4.0), parent=p)
    K.kscale(btn, [(F(9.4), 1.0), (F(9.7), 1.2), (F(10.0), 1.0), (F(10.3), 1.2)])
    del scr
    return p


# ---------------------------------------------------------------- characters
def vic_pose(a):
    for s, x in ((1, "l"), (-1, "r")):
        K.aim(a, f"thigh_{x}", (0.16 * s, -1, 0.12))
        K.aim(a, f"calf_{x}", (0.05 * s, -0.3, -1))
        K.aim(a, f"foot_{x}", (0.08 * s, -1, -0.3))
    K.aim(a, "spine_01", (0, 0.32, 1))
    K.aim(a, "spine_02", (0.05, 0.28, 1))
    K.aim(a, "spine_03", (0.12, 0.2, 1))
    K.aim(a, "neck_01", (0.45, 0.12, 1))
    K.aim(a, "head", (0.8, 0.1, 0.6), roll=40)
    for s, x in ((1, "l"), (-1, "r")):
        K.aim(a, f"upperarm_{x}", (0.35 * s, -0.05, -1))
        K.aim(a, f"lowerarm_{x}", (0.2 * s, -0.8, -0.45))
        K.aim(a, f"hand_{x}", (0.1 * s, -0.55, -1))
    K.curl(a, [f"{f}_0{i}_{x}" for f in ("index", "middle", "ring", "pinky") for i in (1, 2, 3) for x in "lr"], 18)


def _ast_arms(a, r_up, r_lo, r_wr, l_up=(0.2, -0.05, -1), l_lo=(0.12, -0.3, -1)):
    for b in ("upperarm01.R", "upperarm02.R"):
        K.aim(a, b, r_up)
    for b in ("lowerarm01.R", "lowerarm02.R"):
        K.aim(a, b, r_lo)
    K.aim(a, "wrist.R", r_wr)
    for b in ("upperarm01.L", "upperarm02.L"):
        K.aim(a, b, l_up)
    for b in ("lowerarm01.L", "lowerarm02.L"):
        K.aim(a, b, l_lo)


def ast_phone(a, head=(0, -0.28, 1), eyes=0.0):
    _ast_arms(a, (-0.12, -0.3, -1), (0.35, -1, 0.6), (0.4, -0.7, 0.6))
    for b in ("neck01", "neck02", "neck03"):
        K.aim(a, b, (0, -0.08, 1))
    K.aim(a, "head", head)
    if eyes:
        for e in ("eye.L", "eye.R"):
            K.turn(a, e, (0, 0, 1), eyes)


def ast_lean(a):
    for i, b in enumerate(("spine05", "spine04", "spine03", "spine02", "spine01")):
        K.aim(a, b, (0, -0.12 - 0.05 * i, 1))
    ast_phone(a, head=(0, -0.42, 1))


def ast_gesture(a):
    _ast_arms(a, (-0.35, -0.5, -1), (-0.25, -0.9, 0.95), (-0.2, -0.5, 1), l_lo=(0.15, -0.6, -1))
    K.aim(a, "head", (0.08, -0.05, 1))


def ast_flinch(a):
    ast_phone(a, head=(0.25, -0.1, 1))


def ghost_pose(a):
    _ast_arms(a, (-0.12, -0.05, -1), (-0.05, -0.2, -1), (0, -0.2, -1))
    K.aim(a, "head", (0.0, 0.32, 1))


def det_rig(D, M):
    """First-person right arm: MPFB detective masked to the right arm, gloved hand, IK to camera-space targets."""
    arm, meshes = D["arm"], D["meshes"]
    keep = {"upperarm_r", "lowerarm_r", "hand_r"} | {f"{f}_0{i}_r" for f in ("thumb", "index", "middle", "ring", "pinky") for i in (1, 2, 3)}
    handset = keep - {"upperarm_r", "lowerarm_r"}
    for o in meshes:
        nm = o.name.lower()
        if not ("body" in nm or "casualsuit" in nm):
            o.hide_render = True
            continue
        names = {g.index: g.name for g in o.vertex_groups}
        vg = o.vertex_groups.new(name="POVARM")
        sel, hand_v = [], set()
        for v in o.data.vertices:
            tot = sum(g.weight for g in v.groups if g.group in names)
            a = sum(g.weight for g in v.groups if names.get(g.group) in keep)
            h = sum(g.weight for g in v.groups if names.get(g.group) in handset)
            if tot > 0 and a / tot > 0.5:
                sel.append(v.index)
            if tot > 0 and h / tot > 0.6:
                hand_v.add(v.index)
        if sel:
            vg.add(sel, 1.0, "REPLACE")
        mk = o.modifiers.new("povmask", "MASK")
        mk.vertex_group = "POVARM"
        if "body" in nm:
            o.data.materials.append(M["glove"])
            gi = len(o.data.materials) - 1
            for p in o.data.polygons:
                if all(v in hand_v for v in p.vertices):
                    p.material_index = gi
    pova = K.empty("POVA")
    K.anchor_to_cams(pova, ["badge", "door"])
    Rm = Matrix(((-1, 0, 0), (0, 0, 1), (0, 1, 0)))  # char space -> camera space (front -Y -> -Z, up +Z -> +Y)
    eye = Vector((0.0, -0.09, 1.70))
    arm.parent = pova
    arm.matrix_parent_inverse.identity()
    arm.matrix_basis = Matrix.Translation(-(Rm @ eye) + Vector((0.02, -0.04, -0.12))) @ Rm.to_4x4()
    tgt, pole, aimt = K.empty("HANDT", parent=pova), K.empty("POLE", (0.45, -0.6, 0.05), pova), K.empty("HANDAIM", parent=pova)
    ik = arm.pose.bones["lowerarm_r"].constraints.new("IK")
    ik.target, ik.pole_target, ik.chain_count, ik.use_tail = tgt, pole, 2, True
    ik.pole_angle = rad(-90)
    dt = arm.pose.bones["hand_r"].constraints.new("DAMPED_TRACK")
    dt.target, dt.track_axis = aimt, "TRACK_Y"
    return pova, tgt, aimt


def G_CAM(name):
    return K.G["shots"][name]["cam"]


def key_cam(o, keys):
    for t, loc in keys:
        o.location = loc
        o.keyframe_insert("location", frame=F(t))


# ---------------------------------------------------------------- build
G_S = {}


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
    ph.hdri_world(sc, "modern_buildings_night", "1k", strength=0.12)
    K.G["font"] = K.font()
    M = materials()
    E = build_set(M)
    ceil_props = dress()
    clock = build_clock(M)
    for o in clock.children_recursive:
        if o.type == "MESH" and o.name.startswith(("clk_bezel", "clk_back")):
            K.hull(o, M["hullG_clk"], 0.01)
    K.vis(M["hullG_clk"], [(1, 0.0), (F(14.4), 0.0), (F(14.5), 1.0), (F(17.36) - 1, 1.0), (F(17.36), 0.0),
                           (F(20.06), 0.0), (F(20.1), 1.0)])

    # ---- lights: cool moonlight base + amber practicals + 3-point per character
    K.light("AREA", (0.0, 5.05, 1.6), 110, (0.45, 0.6, 1.0), (1.8, 1.5), name="moon", target=(0.0, 2.0, 1.0))
    K.light("SPOT", (0.2, 6.4, 2.9), 1600, (0.55, 0.7, 1.0), 0.05, name="shafts", target=(0.4, 2.6, 0.4), spot=38)
    bpy.data.objects["shafts"].data.energy = 650
    K.light("POINT", (-0.47, 4.02, 1.16), 45, (1.0, 0.6, 0.28), 0.03, name="desklamp")
    for x in (-1.3, 1.3):
        K.light("POINT", (x, 5.05, 1.95), 30, (1.0, 0.62, 0.3), 0.04, name="sconce_o")
    for x in (-1.0, 3.0):
        K.light("POINT", (x, -2.45, 2.05), 45, (1.0, 0.62, 0.3), 0.04, name="sconce_h")
    K.light("POINT", (0.3, 2.9, 2.25), 22, (1.0, 0.7, 0.4), 0.05, name="ceilinglamp")
    K.light("AREA", (-0.4, -1.4, 2.62), 70, (0.55, 0.68, 1.0), (2.5, 1.0), name="hall_cool", target=(-0.4, -1.4, 0))
    K.light("AREA", (1.0, 1.4, 2.62), 45, (0.55, 0.68, 1.0), (2.0, 1.5), name="office_cool", target=(1.0, 1.4, 0))
    vf = Vector((-0.51, -0.86, 0))
    K.three_point("vic", VC, vf, key=45, rim_col=(1.0, 0.12, 0.08), h=1.3)
    K.three_point("ast_door", DOORWAY, (0, 1, 0), key=55, rim_col=(1.0, 0.15, 0.08))
    K.three_point("ast_recep", RECEP, (-0.79, 0.61, 0), key=40, rim_col=(1.0, 0.6, 0.3))
    K.three_point("ast_hero", HERO, (0, 1, 0), key=50, rim_col=(1.0, 0.2, 0.1))
    K.three_point("ghost", GHOST, (0, -1, 0), key=25, rim_col=(0.4, 0.85, 1.0))

    # ---- people (MPFB, CC0 assets)
    V = K.char("VIC", TAG)
    A = K.char("AST", TAG)
    GH = K.char("AST", TAG)
    DT = K.char("DET", TAG)
    va = V["arm"]
    va.rotation_euler = (0, 0, rad(-30))
    K.pose_reset(va)
    vic_pose(va)
    K.upd()
    pel = K.bone_world(va, "pelvis")
    va.location += Vector((VC.x, VC.y + 0.02, 0.5)) - pel + Vector((0, 0, 0))
    K.upd()
    K.hull_char(V["meshes"], M["hullR"], 0.012)
    K.vis(M["hullR"], [(1, 1.0), (F(6.2) - 1, 1.0), (F(6.2), 0.0), (F(7.2) - 1, 0.0), (F(7.2), 1.0)])
    # key in the breast pocket (bone-parented to the chest)
    key = build_key(M)
    pb = va.pose.bones["spine_03"]
    Mw = va.matrix_world @ pb.matrix
    xa, ya, za = (Mw.col[i].xyz.normalized() for i in range(3))
    pocket = Mw.translation + ya * 0.16 + za * 0.205 + xa * 0.085
    key.matrix_world = Matrix.Translation(pocket - ya * 0.018) @ Matrix((xa, ya, za)).transposed().to_4x4()
    slit = K.box(-0.035, 0.035, -0.003, 0.003, -0.004, 0.004, K.mat("pocketslit", (0.01, 0.01, 0.012), 0.8), bevel=0.0)
    slit.matrix_world = Matrix.Translation(pocket - ya * 0.012 + za * 0.004) @ Matrix((xa, ya, za)).transposed().to_4x4()
    K.bone_parent(key, va, "spine_03")
    K.bone_parent(slit, va, "spine_03")
    K.upd()
    KEYW = key.matrix_world.translation.copy() + ya * 0.03
    KEYN = za.copy()

    aa = A["arm"]
    phone = build_phone(M)
    K.pose_reset(aa)
    aa.location, aa.rotation_euler = DOORWAY, (0, 0, rad(180))
    ast_phone(aa)
    K.upd()
    wr = aa.matrix_world @ aa.pose.bones["wrist.R"].matrix
    phone.matrix_world = Matrix.Translation((wr @ Vector((0, 0.07, 0.03)))) @ Matrix(
        (wr.col[0].xyz, wr.col[2].xyz, -wr.col[1].xyz)).transposed().to_4x4()
    K.bone_parent(phone, aa, "wrist.R")
    sweat = K.prim("S", (0.004, 0.0055, 0.004), m=M["glass"], name="sweat")
    hd = aa.matrix_world @ aa.pose.bones["head"].matrix
    sweat.matrix_world = Matrix.Translation(hd.translation + hd.col[1].xyz * 0.13 + hd.col[2].xyz * 0.075 - hd.col[0].xyz * 0.055)
    K.bone_parent(sweat, aa, "head")
    sweat.keyframe_insert("location", frame=F(18.9))
    sweat.location.y -= 0.025
    sweat.keyframe_insert("location", frame=F(20.0))
    K.show(sweat, [(18.4, 20.06)])

    # assistant blocking per shot (location, rot z) and poses
    K.place_track(aa, [(0.0, DOORWAY, 180), (7.2, HERO, 180), (8.5, RECEP, FACE_DOOR),
                       (11.7, Vector((DC, -0.62, 0)), 180), (13.2, DOORWAY, 180)])
    for o in A["meshes"] + [phone]:
        K.hide_during(o, [(0.0, 3.1)])
    K.pose_track(aa, [(3.1, 7.2, ast_phone, lambda a: ast_phone(a, head=(0, -0.2, 1))),
                      (7.2, 8.5, lambda a: ast_phone(a, head=(0, -0.4, 1)), ast_lean),
                      (8.5, 9.4, ast_phone, ast_flinch),
                      (9.4, 13.2, ast_phone, None),
                      (13.2, 14.1, ast_gesture, None),
                      (14.1, 18.4, ast_phone, None),
                      (18.4, 20.92, lambda a: ast_phone(a, head=(0, -0.05, 1)), lambda a: ast_phone(a, head=(0, -0.08, 1), eyes=24))])
    # ghost of the assistant inside the office, looking up at the clock
    ga = GH["arm"]
    ga.location, ga.rotation_euler = GHOST, (0, 0, 0)
    K.pose_reset(ga)
    ghost_pose(ga)
    for o in GH["meshes"]:
        for s in o.material_slots:
            s.link, s.material = "OBJECT", M["ghost"]
        o.visible_shadow = False
    K.show(ga, [(17.36, 18.4)])

    # ---- cameras: 19 shots, every one moving (Section 14 step 2)
    cs = K.cam_shot
    s = S("clock_open")
    cs("clock_open", *s, [(0.0, (1.25, 0.34, 1.95), CLK), (0.6, (1.25, 1.65, 1.8), CLK - Vector((0, 0, 0.15))),
                          (1.0, (1.22, 1.8, 1.79), CLK - Vector((0, 0, 0.16)))],
       lens=[(0.0, 100), (0.12, 100), (0.6, 35), (1.0, 34)], fstop=2.4, focus=CLK, whip_out=-80)
    s = S("badge")
    bob = [(u, (-1.1 + 0.01 * u, -1.98 + 0.33 * u, 1.62 + (0.012 if i % 2 else -0.012)), (-1.1, 0.0, 1.45))
           for i, u in enumerate((0.0, 0.25, 0.5, 0.75, 1.0))]
    cs("badge", *s, bob, lens=(22, 22), fstop=2.8, focus=(0, 0, 0), whip_in=80)
    s = S("door")
    cs("door", *s, [(0.0, (-1.1, -1.2, 1.62), (-1.1, 1.0, 1.4)), (0.32, (-1.1, -0.58, 1.62), (-0.9, 2.0, 1.3)),
                    (0.5, (-1.05, 0.22, 1.6), (0.6, 3.3, 1.0)), (1.0, (-0.98, 0.62, 1.56), (VC.x, VC.y, 0.95))],
       lens=[(0.0, 22), (0.44, 22), (0.55, 50), (1.0, 52)], fstop=4.0,
       focus=[(0.0, (-1.1, -0.1, 1.2)), (0.4, (-1.1, -0.1, 1.2)), (0.5, (VC.x, VC.y, 1.0))], whip_out=75)
    s = S("ast_door")
    cs("ast_door", *s, [(0.0, (-0.98, 0.78, 0.66), (DC, -0.42, 1.1)), (1.0, (-1.02, 0.66, 0.64), (DC, -0.42, 1.12))],
       lens=(20, 20), fstop=2.8, focus=(DC, -0.42, 1.72), whip_in=-75, whip_out=-80)
    s = S("lock")
    cs("lock", *s, [(0.0, (-0.3, -0.66, 1.22), (-0.68, -0.12, 1.1)), (1.0, (-0.42, -0.6, 1.2), (-0.7, -0.12, 1.1))],
       lens=(50, 55), fstop=2.8, focus=[(0.0, (-0.6, -0.17, 1.15)), (0.45, (-0.6, -0.17, 1.15)), (0.75, (-0.73, -0.11, 1.12))],
       whip_in=80)
    s = S("key_high")
    cs("key_high", *s, [(0.0, (0.05, 2.5, 2.35), KEYW), (1.0, (0.5, 2.3, 2.38), KEYW)], lens=(28, 30), fstop=4.0, focus=KEYW)
    s = S("key_macro")
    KEYN = (Vector((0.5, 2.3, 2.38)) - KEYW).normalized()
    side = KEYN.cross(Vector((0, 0, 1))).normalized()
    cs("key_macro", *s, [(0.0, KEYW + KEYN * 0.34, KEYW), (1.0, KEYW + KEYN * 0.30 + side * 0.035, KEYW)],
       lens=(85, 85), crash=(35, 85, 6), fstop=2.8, focus=KEYW, whip_out=80)
    s = S("ast_hero")
    cs("ast_hero", *s, [(0.0, (0.34, -0.42, 0.62), (HERO.x, HERO.y, 1.12)), (1.0, (0.3, -0.62, 0.62), (HERO.x, HERO.y, 1.18))],
       lens=(20, 20), fstop=2.8, focus=(HERO.x, HERO.y + 0.1, 1.68), whip_in=-80)
    s = S("gunshot")
    fd = Vector((-0.79, 0.61, 0))
    rt = Vector((fd.y, -fd.x, 0))  # assistant's right side
    ots = RECEP - fd * 0.62 + rt * 0.3 + Vector((0, 0, 1.68))
    cs("gunshot", *s, [(0.0, ots, (DC, -0.12, 1.25)), (1.0, ots + fd * 0.12, (DC, -0.12, 1.2))],
       lens=(40, 42), fstop=3.2, focus=(DC, -0.12, 1.2), shake=(8.96,))
    s = S("phone")
    sc.frame_set(F(9.95))
    K.upd()
    PW = phone.matrix_world.translation.copy()
    PN = phone.matrix_world.col[2].xyz.normalized()
    cs("phone", *s, [(0.0, PW + PN * 0.25 + rt * 0.05 + Vector((0, 0, 0.03)), PW),
                     (1.0, PW + PN * 0.23 + rt * 0.02 + Vector((0, 0, 0.03)), PW)],
       lens=(50, 50), fstop=2.8, focus=PW)
    s = S("plan")
    cs("plan", *s, [(0.0, (-0.2, -0.75, 7.0), ("E", (0, 0, 0))), (1.0, (-0.25, -0.65, 7.0), ("E", (0, 0, 6)))],
       ortho=(5.7, 5.1), noise=0.5)
    s = S("threshold")
    cs("threshold", *s, [(0.0, (-0.1, -1.95, 2.4), (DC, -0.32, 0.35)), (1.0, (-0.62, -1.3, 2.02), (DC, -0.28, 0.3))],
       lens=(24, 24), fstop=5.6, focus=(DC, -0.3, 0.2), whip_out=-80)
    s = S("tells_you")
    cs("tells_you", *s, [(0.0, (-0.35, 1.5, 1.55), (DC, -0.42, 1.42)), (1.0, (-0.8, 1.62, 1.55), (DC, -0.42, 1.42))],
       lens=(40, 40), fstop=3.2, focus=(DC, -0.42, 1.7), whip_in=80, whip_out=-80)
    s = S("wall_clock")
    cs("wall_clock", *s, [(0.0, (0.35, 2.6, 1.55), CLK), (1.0, (0.55, 2.2, 1.62), CLK - Vector((0, 0, 0.05)))],
       lens=(50, 52), crash=(24, 50, 6), fstop=3.5, focus=CLK, whip_in=80)
    s = S("nine_ten")
    cs("nine_ten", *s, [(0.0, (1.33, 0.42, 2.0), CLK + Vector((0.03, 0, 0.02))), (1.0, (1.19, 0.34, 1.93), CLK - Vector((0.02, 0, 0)))],
       lens=(85, 90), fstop=2.0, focus=[(0.0, CLK + Vector((-0.06, 0.05, 0))), (0.5, CLK + Vector((0, 0.06, 0)))])
    s = S("sightline")
    cs("sightline", *s, [(0.0, (0.1, -0.2, 7.0), ("E", (0, 0, 0))), (1.0, (0.12, -0.15, 7.0), ("E", (0, 0, -7)))],
       ortho=(3.9, 3.3), noise=0.5)
    s = S("ghost")
    gh = GHOST + Vector((0, 0, 1.7))
    cs("ghost", *s, [(0.0, (-0.1, 1.85, 1.6), gh), (1.0, (0.75, 2.1, 1.4), gh)], lens=(35, 38), fstop=2.8, focus=gh)
    s = S("reveal")
    eyes = Vector((DC, -0.5, 1.74))
    cs("reveal", *s, [(0.0, (-1.05, 1.35, 1.64), eyes), (1.0, (-1.08, 0.24, 1.73), eyes)],
       lens=[(0.0, 50), (1.0, 85)], fstop=2.0, focus=eyes)
    s = S("clock_end")
    cs("clock_end", *s, [(0.0, (1.22, 1.8, 1.79), CLK - Vector((0, 0, 0.16))), (0.75, (1.25, 0.5, 1.93), CLK),
                         (1.0, (1.25, 0.34, 1.95), CLK)],
       lens=[(0.0, 34), (0.35, 35), (0.8, 100), (1.0, 100)], fstop=2.4, focus=CLK)

    sc.frame_set(1)
    # ---- first-person arm + badge (needs the badge/door cameras)
    pova, handt, handaim = det_rig(DT, M)
    wallet, flap = build_badge(M, pova)
    t0 = S("badge")[0]
    for t, a in ((t0, 178), (t0 + 0.12, 178), (t0 + 0.38, 0)):
        flap.rotation_euler = (0, rad(-a), 0)
        flap.keyframe_insert("rotation_euler", index=1, frame=F(t))
    key_cam(handt, [(t0, (0.16, -0.3, -0.36)), (t0 + 0.3, (0.05, -0.045, -0.38)), (t0 + 0.85, (0.055, -0.035, -0.37)),
                    (1.72, (0.2, -0.32, -0.3)), (1.85, (0.12, -0.08, -0.42)), (2.1, (0.1, -0.05, -0.5)),
                    (2.3, (0.28, -0.45, -0.25))])
    key_cam(handaim, [(t0, (0.1, -0.18, -0.4)), (t0 + 0.3, (-0.03, 0.05, -0.4)), (t0 + 0.85, (-0.025, 0.085, -0.39)),
                      (1.72, (0.2, -0.15, -0.34)), (1.85, (0.12, 0.08, -0.46)), (2.1, (0.1, 0.11, -0.54)), (2.3, (0.28, -0.3, -0.3))])
    # wallet held in the gloved hand: place it facing the lens at mid-shot, then bone-parent to the hand
    sc.frame_set(F(t0 + 0.5))
    K.upd()
    hm = DT["arm"].matrix_world @ DT["arm"].pose.bones["hand_r"].matrix
    cm = G_CAM("badge").matrix_world
    palm = hm.translation + hm.col[1].xyz.normalized() * 0.06
    rot = cm.to_3x3() @ Matrix.Rotation(rad(-14), 3, "X") @ Matrix.Rotation(rad(-8), 3, "Y")
    wallet.matrix_world = Matrix.Translation(palm + cm.col[2].xyz.normalized() * 0.02 + cm.col[0].xyz.normalized() * -0.05) @ rot.to_4x4()
    K.bone_parent(wallet, DT["arm"], "hand_r")
    sc.frame_set(1)
    fb = bpy.data.objects["FOCUS_badge"]
    fb.animation_data_clear()
    fb.parent, fb.location = wallet, (0, 0, 0)
    K.show(wallet, [(t0, 1.7)])
    for o in DT["meshes"]:
        if not o.hide_render:
            K.show(o, [(t0, 2.4)])
    da = DT["arm"]
    K.pose_reset(da)
    grip = [f"{f}_0{i}_r" for f in ("index", "middle", "ring", "pinky") for i in (1, 2, 3)]
    K.curl(da, grip, 38)
    K.pose_key(da, F(t0))
    K.pose_reset(da)
    K.curl(da, grip, 6)
    K.pose_key(da, F(1.7) - 0.45)

    # ---- door per shot (closed, opens in "door", closed in lock / gunshot / phone cheats, open later)
    hz = E["hinge"]
    for t, ang, mode in ((0.0, 0, "CONSTANT"), (1.9, 0, "BEZIER"), (2.25, 100, "CONSTANT"), (3.94, 0, "CONSTANT"),
                         (5.24, 100, "CONSTANT"), (8.5, 0, "CONSTANT"), (10.5, 100, "CONSTANT")):
        hz.rotation_euler = (0, 0, rad(ang))
        fr = 1 if t <= 0 else (F(t) if mode == "BEZIER" or t == 2.25 else F(t) - 0.5)
        hz.keyframe_insert("rotation_euler", index=2, frame=fr)
        K.interp_at(hz, fr, mode)

    # ---- clue graphics
    # gunshot sound pulses from the door (hallway side)
    for i in range(3):
        rg = K.prim("T", (0.25, 0.012), (DC, -0.2, 1.2), (rad(90), 0, 0), M["ring"], name="pulse")
        t = 8.94 + i * 0.12
        K.kscale(rg, [(1, 0.0), (F(t) - 1, 0.0), (F(t), 0.3), (F(t + 0.45), 3.2), (F(t + 0.45) + 1, 0.0)])
    # claimed route: dotted path from reception to the doorway, stops outside; red X on the threshold
    a0, a1 = Vector((0.42, -1.3, 0.012)), Vector((DC + 0.05, -0.6, 0.012))
    for i in range(11):
        d = K.prim("C", (0.05, 0.05, 0.006), a0.lerp(a1, i / 10), m=M["neonG"], name="dot", verts=16)
        K.pop(d, 10.62 + i * 0.08, 13.2)
    xm = K.poly("redX", K.x_pts(0.34), 0.01, M["neonR"], loc=(DC, -0.2, 0.015))
    K.pop(xm, 12.3, 13.2)
    # no forced entry: green checks on the lock and on the frame (hallway face)
    for loc in ((-0.73, -0.112, 1.165), (-0.605, -0.178, 1.17)):
        ck = K.poly("check", K.check_pts(0.055), 0.004, M["neonG"], loc=loc, rot=(rad(90), 0, 0))
        K.pop(ck, 4.35 + (0.25 if loc[0] > -0.7 else 0.0), 5.24)
    # sightline from the doorway to the clock is blocked by the wall
    eyeh, hit = Vector((DC, -0.42, 1.74)), Vector((0.45, -0.15, 1.86))
    ln = (hit - eyeh)
    beam = K.prim("C", (0.018, 0.018, ln.length / 2), eyeh + ln / 2, m=M["neonG"], name="sightline")
    beam.rotation_euler = ln.to_track_quat("Z", "Y").to_euler()
    xw = K.poly("wallX", K.x_pts(0.3), 0.01, M["neonR"], loc=hit + Vector((0, 0, 0.05)))
    K.show(beam, [(16.2, 17.36)])
    K.pop(xw, 16.7, 17.36)
    # ceilings out of the top-down plan shots
    for o in E["ceil"] + [p for p in ceil_props if p] + [E["fog"]]:
        K.hide_during(o, [S("plan"), S("sightline")])

    # ---- captions, stopper, compositor
    cap = K.captions(sc, W, D, CLUE, DANGER, EMPH, "ONE DETAIL\nGIVES HIM AWAY", 3.94, tl._n)
    K.compositor(sc, cap)
    print(f"BUILD_OK objects={len(bpy.data.objects)} frames={sc.frame_end} D={D} shots={len(K.G['shots'])}")
    print("KEYW", tuple(round(x, 3) for x in KEYW), "PHONE", tuple(round(x, 3) for x in PW))
