"""Fotorealistische tool-renders voor Topschilder (Blender 4.5 LTS, Cycles, CPU).

Gebruik (vanuit de projectmap):
    "/Applications/Blender 4.5.app/Contents/MacOS/Blender" -b --factory-startup -t 3 \
        --python renders/blender/ts_tools.py -- <kleuren|calculator|inspiratie> [samples] [schaal]

Schrijft fotos/renders/tool-<naam>-{1600,800,400}.webp. Alles is procedureel (geen downloads).
'schaal' (bijv. 0.25) is voor snelle proefrenders; die schrijven naar TS_PROEF als die is gezet.
"""
import math
import os
import random
import sys

import bpy
from mathutils import Vector

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ts_lib as L  # noqa: E402

RAL6009, RAL7016, CREAM = "#27352a", "#383e42", "#e9dfc6"

FAMILIES = [
    ["#f4efe2", "#ece2cb", "#e2d3b0", "#d6c290", "#c4ab6e"],
    ["#e7d9b8", "#d3b77e", "#b8924e", "#8f6a33", "#6a4c25"],
    ["#d9a59a", "#b96a5c", "#8e3a2b", "#6e2a24", "#4c1d1a"],
    ["#c9d3c0", "#94a68a", "#5f7a5a", "#3b5442", "#2d4b3c"],
    ["#b9c4b4", "#7f9480", "#4a6150", "#33443a", RAL6009],
    ["#c8d0d6", "#93a2ae", "#5f7282", "#3b5068", "#28394a"],
    ["#d7d8d6", "#a9acab", "#787d7f", "#53595c", RAL7016],
    ["#cfcac2", "#9e978c", "#6f675d", "#4b4540", "#2e2a27"],
]


# ---------------------------------------------------------------------------
# Kleurenkiezer: voordeur halverwege het schilderen (crème -> RAL 6009)
# ---------------------------------------------------------------------------

def scene_kleuren():
    L.world((0.52, -0.6, 0.62), clouds=0.4)
    L.street_opposite()
    DX, DW, DY, DH = 0.0, 1.0, 0.15, 2.3
    L.brick_wall("gevel", -1.6, 4.8, 2.9, [(1.6 + DX, DY, DW, DH)], seed=3, plinth=0.45)
    # kozijn (oud crème, verweerd, met haarscheurtjes)
    fr = L.MB()
    fw, fd, fy = 0.09, 0.11, 0.06
    fr.box((DX + fw / 2, fy + fd / 2, DY + DH / 2), (fw, fd, DH), 0)
    fr.box((DX + DW - fw / 2, fy + fd / 2, DY + DH / 2), (fw, fd, DH), 0)
    fr.build("kozijn", [L.mat_paint(CREAM, "z", old=True)], bevel=0.004, seg=3)
    # deurblad
    lx0, lx1 = DX + fw + 0.004, DX + DW - fw - 0.004
    lw = lx1 - lx0
    lt = 0.045
    LY = 0.072 + lt / 2
    st, br, mrz, mrh = 0.125, 0.23, 0.98, 0.16
    lz0 = DY + 0.012
    wet_top = 0.86
    dm = L.MB()
    GV, GX, OV, OX, BR = 0, 1, 2, 3, 4
    dm.box((lx0 + st / 2, LY - 0.0003, (lz0 + wet_top) / 2), (st, lt + 0.0006, wet_top - lz0), GV)
    dm.box((lx0 + st / 2, LY, (wet_top + DY + DH) / 2), (st, lt, DY + DH - wet_top), OV)
    dm.box((lx1 - st / 2, LY, lz0 + (DH - 0.02) / 2), (st, lt, DH - 0.02), OV)
    dm.box(((lx0 + lx1) / 2, LY - 0.0003, lz0 + br / 2), (lw - 2 * st + 0.002, lt + 0.0006, br), GX)
    dm.box(((lx0 + lx1) / 2, LY, mrz + mrh / 2), (lw - 2 * st + 0.002, lt, mrh), OX)
    px0, px1, pz0, pz1 = lx0 + st, lx1 - st, lz0 + br, mrz
    pw, ph = px1 - px0, pz1 - pz0
    dm.box(((px0 + px1) / 2, LY + 0.008, (pz0 + pz1) / 2), (pw + 0.01, 0.018, ph + 0.01), GV)
    for w_, h_, x_, z_ in ((pw, 0.014, 0, -ph / 2 + 0.007), (pw, 0.014, 0, ph / 2 - 0.007), (0.014, ph, -pw / 2 + 0.007, 0), (0.014, ph, pw / 2 - 0.007, 0)):
        dm.box(((px0 + px1) / 2 + x_, LY - lt / 2 + 0.006, (pz0 + pz1) / 2 + z_), (w_, 0.012, h_), GV)
    dm.box(((px0 + px1) / 2, LY + 0.008, mrz + mrh + 0.6), (pw + 0.01, 0.018, 1.2), OV)
    dm.box(((lx0 + lx1) / 2, 0.072 - 0.005, mrz + mrh / 2), (0.3, 0.012, 0.06), BR)
    dm.box(((lx0 + lx1) / 2, LY, lz0 - 0.004), (lw, 0.03, 0.012), 5)
    # natte rand: een paar groene streken die over het crème uitlopen
    dm.box((lx0 + st * 0.45, 0.072 - 0.0003, wet_top + 0.02), (st * 0.85, 0.0006, 0.05), GV)
    dm.build("deur", [L.mat_paint(RAL6009, "z", wet=True), L.mat_paint(RAL6009, "x", wet=True), L.mat_paint(CREAM, "z", old=True),
                      L.mat_paint(CREAM, "x", old=True), L.mat_metal("#b48a4a", 0.38), L.mat_simple("tochtstrip", "#2a2a2a", 0.7)],
             bevel=0.003, seg=3)
    # verhoogd middenveld van het paneel: schuine rand via een grote afschuining
    rp = L.MB()
    rp.box(((px0 + px1) / 2, LY - 0.006, (pz0 + pz1) / 2), (pw - 0.03, 0.02, ph - 0.03), 0)
    ob = rp.build("paneel", [L.mat_paint(RAL6009, "z", wet=True)], bevel=0.022, seg=1)
    ob.modifiers["bevel"].limit_method = "NONE"
    # hardstenen stoep, tegels
    st_ = L.MB()
    st_.box((DX + DW / 2, -0.06, DY / 2), (DW + 0.16, 0.42, DY))
    st_.build("stoep", [L.mat_bluestone()], bevel=0.006, seg=3)
    L.tile_paving("tegels", -1.6, 2.2, -2.4, -0.27, seed=5)
    L.tile_paving("tegels-l", -1.6, DX - 0.08, -0.27, 0.0, seed=6)
    L.tile_paving("tegels-r", DX + DW + 0.08, 2.2, -0.27, 0.0, seed=7)
    # afplaktape op de drempel langs de deur
    L.tape_strip("tape", DW - 0.02, (DX + DW / 2, 0.05, DY + 0.00016))
    L.tape_strip("tape-eind", 0.05, (DX + DW + 0.005, 0.045, DY + 0.006), (0.0, -0.5, 0.2))
    # aankleding
    can, pmat = L.paint_can("blik", RAL6009, (0.66, -0.11, DY), rz=-0.5, seed=2, band="#2f4a38", drip_n=6)
    L.brush("kwast", RAL6009, (0.63, -0.12, DY + 0.19 + 0.009), (-math.pi / 2 + 0.06, 0, 0.85 + math.pi), dip=0.5)
    L.can_lid("deksel", RAL6009, (0.98, -0.42, 0.003), (0.03, -0.05, 0.4))
    L.fan_deck("kleurwaaier", FAMILIES, (0.24, -0.2, DY + 0.0012), (0, 0, -0.3))
    L.tape_roll("taperol", (0.97, -0.02, DY + 0.047), (math.pi / 2, 0, 0.3))
    L.paint_can("blik2", "#f2efe6", (1.32, -0.62, 0.0), rz=2.1, open_=False, seed=7, band="#9aa3a8", drip_n=2)
    L.drop_cloth("stucloper", 2.3, 1.2, (0.5, -0.98, 0.0), rz=0.04, seed=3, folds=1.2, spots=(RAL6009, "#ece2cb", "#f4f1ea", "#8e3a2b"))
    for x, y, r in ((0.48, -0.02, 0.006), (0.52, -0.05, 0.004), (0.83, -0.2, 0.005), (0.12, 0.04, 0.003)):
        L.paint_drop("druppel", (x, y, DY + r * 0.1), r, pmat)
    L.camera((-0.38, -1.2, 1.0), (0.5, -0.05, 0.28), focal=35, fstop=4.0,
             focus=(Vector((0.62, -0.12, 0.27)) - Vector((-0.38, -1.2, 1.0))).length)


# ---------------------------------------------------------------------------
# Maatlabels (UI-laag): emissief, alleen zichtbaar voor de camera
# ---------------------------------------------------------------------------

def _ui_only(ob):
    ob.visible_shadow = False
    ob.visible_diffuse = False
    ob.visible_glossy = False
    ob.visible_transmission = False
    ob.visible_volume_scatter = False
    return ob


def _emit(name, hexs, strength=1.0):
    nt = L.NT(name)
    nt.t.nodes.remove(nt.bsdf)
    em = nt.n("ShaderNodeEmission")
    em.inputs["Color"].default_value = L.srgb(hexs)
    em.inputs["Strength"].default_value = strength
    nt.l(em, "Emission", nt.out, "Surface")
    return nt.m


def dimension(a, b, text, tick, label_off, size=0.13, face=None):
    """Maatlijn tussen a en b (wereldcoördinaten) met eindstreepjes en een label-pil."""
    a, b, tick = Vector(a), Vector(b), Vector(tick).normalized()
    white = _emit("maatlijn", "#ffffff", 3.2)
    mb = L.MB()
    t = 0.02
    d = b - a

    def seg(p, q):
        dd = q - p
        M = dd.to_track_quat("Z", "Y").to_matrix()
        mb.box((p + q) / 2, (t, t, dd.length), 0, M=M)

    seg(a, b)
    for p in (a, b):
        seg(p - tick * 0.13, p + tick * 0.13)
        sl = (d.normalized() + tick).normalized() * 0.07
        seg(p - sl, p + sl)
    _ui_only(mb.build("maatlijn", [white]))
    # label: afgeronde pil met oranje stip en donkere tekst, naar de camera gedraaid
    c = (a + b) / 2 + Vector(label_off)
    cam = bpy.context.scene.camera
    fc = bpy.data.curves.new("labeltekst", "FONT")
    fc.body = text
    fc.size = size
    fc.align_x = "CENTER"
    fc.align_y = "CENTER"
    tob = L.link(bpy.data.objects.new("labeltekst", fc))
    tob.data.materials.append(_emit("labeltekst", "#2b2116", 1.0))
    bpy.context.view_layer.update()
    tw = max(tob.dimensions.x, size * 2)
    pw, ph = tw + size * 1.6, size * 1.45
    import bmesh
    bm = bmesh.new()
    r = ph / 2
    pts = []
    for i in range(17):
        ang = -math.pi / 2 + math.pi * i / 16
        pts.append((pw / 2 - r + r * math.cos(ang), r * math.sin(ang)))
    for i in range(17):
        ang = math.pi / 2 + math.pi * i / 16
        pts.append((-pw / 2 + r + r * math.cos(ang), r * math.sin(ang)))
    vs = [bm.verts.new((x, y, -0.002)) for x, y in pts]
    bm.faces.new(vs)
    dot = [bm.verts.new((-pw / 2 + r * 0.95 + 0.028 * math.cos(2 * math.pi * i / 20), 0.028 * math.sin(2 * math.pi * i / 20), -0.001)) for i in range(20)]
    f2 = bm.faces.new(dot)
    me = bpy.data.meshes.new("labelpil")
    bm.to_mesh(me)
    bm.free()
    me.materials.append(_emit("labelpil", "#ffffff", 3.2))
    me.materials.append(_emit("labelstip", "#f4820b", 2.5))
    me.polygons[-1].material_index = 1
    pob = L.link(bpy.data.objects.new("labelpil", me))
    tob.location.x += size * 0.35
    tob.parent = pob
    pob.location = c
    dirv = cam.location - c
    pob.rotation_euler = dirv.to_track_quat("Z", "Y").to_euler()
    _ui_only(pob)
    _ui_only(tob)


# ---------------------------------------------------------------------------
# Huiscalculator: begane grond jaren-30 twee-onder-een-kap, schilder net begonnen
# ---------------------------------------------------------------------------

def scene_calculator():
    L.world((0.72, -0.42, 0.55), clouds=0.4)
    L.street_opposite(y=-30)
    achtergrond_bomen([(-9, 4, 10), (-12, 9, 12), (-8, 14, 11), (-15, 2, 9)])
    a = L.house_block([
        {"width": 6.2, "door": "R", "frame": "#f2f0ea", "door_color": "#2f3b45"},
        {"width": 6.2, "door": "L", "frame": "#ece2cb", "door_color": "#ece2cb"},
        {"width": 6.2, "door": "R", "frame": "#ece2cb", "door_color": "#ece2cb"},
    ], fascia="#ece2cb", chimneys=(-3.1, 3.1), seed=1)
    u0 = a["units"][1]
    L.tile_paving("voortuin", -10, 4, -6.5, -0.3, seed=11)
    L.tile_paving("strook", -10, 4, -0.3, 0.0, seed=12, base=(0.5, 0.48, 0.45))
    mx, mz, mw, mh = u0["main"]
    dx, dz, dw, dh = u0["door"]
    C = "#ece2cb"
    L.drop_cloth("stucloper", 2.9, 1.0, (mx + 0.1, -0.55, 0.0), seed=5, folds=1.0, spots=(C, "#f4f1ea", "#d9cfb6"))
    _, pmat = L.paint_can("blik1", C, (mx - 0.55, -0.42, 0.006), rz=0.6, seed=3, band="#c9b98f", drip_n=5)
    L.paint_can("blik2", "#f4f1ea", (mx - 0.78, -0.27, 0.006), rz=2.4, open_=False, seed=8, band="#8d9aa3", drip_n=1)
    L.paint_can("blik3", C, (mx - 0.62, -0.2, 0.006 + 0.19), rz=1.1, open_=False, seed=9, band="#c9b98f", drip_n=2)
    L.roller_tray("verfbak", C, (mx + 0.45, -0.5, 0.006), rz=0.35)
    L.brush("kwast", C, (mx - 0.25, -0.68, 0.016), (-math.pi / 2, 0, -0.9 + math.pi))
    L.can_lid("deksel", C, (mx - 0.32, -0.52, 0.008), (0.02, 0.02, 0.3))
    L.tape_roll("taperol", (mx + 0.95, -0.3, 0.05), (math.pi / 2, 0, 1.2))
    L.tape_measure("rolmaat", 0.55, (mx + 0.1, -0.8, 0.008), rz=-0.15)
    cam = L.camera((mx + 0.2, -4.7, 1.38), (mx, 0.0, 1.38), focal=26, fstop=7.1, focus=4.4, shift_y=0.02, level=True)
    dimension((mx - mw / 2, -0.14, mz - 0.3), (mx + mw / 2, -0.14, mz - 0.3), "250 cm", (0, 0, 1), (0, -0.05, -0.2))
    dimension((dx + dw / 2 + 0.22, -0.14, dz), (dx + dw / 2 + 0.22, -0.14, dz + dh), "255 cm", (1, 0, 0), (0.5, -0.05, 0))


# ---------------------------------------------------------------------------
# Inspiratie: rij van vier jaren-30 woningen in vier kleurcombinaties
# ---------------------------------------------------------------------------

def scene_inspiratie():
    L.world((0.62, -0.53, 0.58), clouds=0.55)
    L.street_opposite(y=-20)
    units = [
        {"width": 5.6, "door": "R", "frame": "#f2f0ea"},
        {"width": 5.6, "door": "L", "frame": "#ece2cb"},
        {"width": 5.6, "door": "R", "frame": "#2d4b3c", "sash": "#ece2cb", "door_color": "#2d4b3c"},
        {"width": 5.6, "door": "L", "frame": "#6b2420", "sash": "#ece2cb", "door_color": "#6b2420"},
        {"width": 5.6, "door": "R", "frame": "#383e42"},
        {"width": 5.6, "door": "L", "frame": "#f2f0ea", "door_color": "#5b2b2a"},
        {"width": 5.6, "door": "R", "frame": "#ece2cb"},
    ]
    a = L.house_block(units, fascia="#ece6d8", chimneys=(-11.2, -5.6, 0.0, 5.6, 11.2), seed=2)
    W = a["W"]
    gd = 4.2
    L.tile_paving("tuinen", -30, 30, -gd, 0.0, seed=21, base=(0.55, 0.53, 0.5))
    L.tile_paving("stoep", -30, 30, -gd - 2.4, -gd - 0.22, seed=22, base=(0.6, 0.58, 0.55))
    doors = [u["door"][0] for u in a["units"]]
    xs = -W / 2 - 2
    segs = []
    for d in doors:
        segs.append((xs, d - 0.6))
        xs = d + 0.6
    segs.append((xs, W / 2 + 2))
    cap = L.MB()
    for i, (p, q) in enumerate(segs):
        for ob in muur(f"tuinmuur{i}", p, q - p, 0.5, seed=40 + i):
            ob.location.y = -gd - 0.2
        cap.box(((p + q) / 2, -gd - 0.15, 0.525), (q - p + 0.04, 0.16, 0.05))
    for i in range(len(units) + 1):
        x = -W / 2 + i * 5.6
        for ob in muur(f"erfmuur{i}", 0, gd, 0.5, seed=60 + i):
            ob.rotation_euler.z = -math.pi / 2
            ob.location.x = x - 0.05
        cap.box((x, -gd / 2, 0.525), (0.16, gd, 0.05))
    cap.build("afdekbanden", [L.mat_bluestone()], bevel=0.006)
    asph = L.MB()
    asph.box((0, -gd - 2.4 - 15, -0.12), (120, 30, 0.1))
    asph.build("straat", [asfalt()])
    # bomen achter het blok (zacht door de scherptediepte)
    achtergrond_bomen([(20, 6, 11), (25, 1, 10), (29, 9, 13), (12, 15, 12), (4, 14, 12), (-5, 15, 12)])
    u1 = a["units"][2]
    _, pm = L.paint_can("blik", "#2d4b3c", (u1["door"][0] - 0.75, -0.5, 0.0), seed=12, band="#2d4b3c", drip_n=4)
    L.brush("kwast", "#2d4b3c", (u1["door"][0] - 0.95, -0.6, 0.01), (-math.pi / 2, 0, -1.2))
    L.camera((-14.4, -7.6, 1.62), (-1.6, 0.3, 2.1), focal=35, fstop=5.6, focus=10.5, shift_y=0.11, level=True)


def achtergrond_bomen(spots, seed=3):
    for k, (x, y, h) in enumerate(spots):
        L.tree(x, y, h, seed=seed + k)


def muur(name, x0, w, h, seed):
    before = set(bpy.data.objects)
    L.brick_wall(name, x0, w, h, (), wall_t=0.1, seed=seed, plinth=0.0, mortar="#9a9488", rollagen=False)
    return [o for o in bpy.data.objects if o not in before]


def asfalt():
    nt = L.NT("asfalt")
    n = nt.noise(400, 3, 0.7)
    m = nt.noise(3, 5, 0.6)
    r = nt.ramp(n.outputs["Fac"], 0.3, 0.7, L.srgb("#2e2d2c"), L.srgb("#56534f"))
    r2 = nt.ramp(m.outputs["Fac"], 0.3, 0.7, (0.85, 0.85, 0.85, 1), (1.05, 1.05, 1.05, 1))
    c = nt.mix(1.0, r.outputs["Color"], r2.outputs["Color"], "MULTIPLY")
    nt.l(c, "Color", nt.bsdf, "Base Color")
    b = nt.bump(n.outputs["Fac"], 0.5, 0.003)
    nt.l(b, "Normal", nt.bsdf, "Normal")
    nt.set(Roughness=0.9)
    return nt.m


SCENES = {
    "kleuren": (scene_kleuren, "tool-kleuren", dict(exposure=-4.2)),
    "calculator": (scene_calculator, "tool-calculator", dict(exposure=-4.2)),
    "inspiratie": (scene_inspiratie, "tool-inspiratie", dict(exposure=-4.2)),
}


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else ["kleuren"]
    name = args[0]
    samples = int(args[1]) if len(args) > 1 else 384
    scale = float(args[2]) if len(args) > 2 else 1.0
    fn, base, opts = SCENES[name]
    random.seed(1)
    L.reset()
    L.setup_render(samples=samples, threads=bpy.app.render_env_threads if hasattr(bpy.app, "render_env_threads") else 3,
                   exposure=float(os.environ.get("TS_EXPOSURE", opts["exposure"])))
    import time
    t0 = time.time()
    fn()
    print('SCENE-TIJD', round(time.time() - t0, 1))
    sc = bpy.context.scene
    sc.render.threads_mode = "AUTO" if "-t" not in sys.argv else "FIXED"
    if "-t" in sys.argv:
        sc.render.threads = int(sys.argv[sys.argv.index("-t") + 1])
    if scale != 1.0:
        sc.render.resolution_percentage = int(scale * 100)
        proef = os.environ.get("TS_PROEF", bpy.app.tempdir)
        sc.render.filepath = os.path.join(proef, f"{base}-proef.png")
        t1 = time.time()
        bpy.ops.render.render(write_still=True)
        print('RENDER-TIJD', round(time.time() - t1, 1))
        print("PROEF", sc.render.filepath)
        return
    if os.environ.get("TS_BLEND"):
        bpy.ops.wm.save_as_mainfile(filepath=os.environ["TS_BLEND"])
    res = L.render_and_save(base, seed=len(name))
    for r in res:
        print("OPGESLAGEN", *r)


main()
