"""Bouwstenen voor de fotorealistische tool-renders van Topschilder (Blender 4.5, Cycles).

Alles is procedureel: geen HDRI's, geen gedownloade assets. Assen: x naar rechts, y de diepte in
(de gevel ligt in het vlak y=0, voor de gevel is y negatief, daar staat de camera), z omhoog.
"""
import math
import os
import random

import bmesh
import bpy
import numpy as np
from mathutils import Euler, Matrix, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "fotos", "renders")


def srgb(hexs):
    """'#rrggbb' -> lineaire RGBA."""
    h = hexs.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (*lin, 1.0)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


# ---------------------------------------------------------------------------
# Mesh-bouwer: veel dozen in één mesh, met per vlak een materiaalindex, kleur en toevalsgetal
# ---------------------------------------------------------------------------

class MB:
    def __init__(self):
        self.v, self.f, self.mi, self.col, self.rnd, self.uv = [], [], [], [], [], []

    def face(self, idx, mat=0, col=(1, 1, 1, 1), rnd=0.0, uv=None):
        self.f.append(idx)
        self.mi.append(mat)
        self.col.append(col)
        self.rnd.append(rnd)
        self.uv.append(uv or [(0, 0)] * len(idx))

    def box(self, c, s, mat=0, col=(1, 1, 1, 1), rnd=None, M=None, taper=None):
        """Doos met middelpunt c en afmetingen s (x, y, z). M: extra rotatiematrix rond c."""
        if rnd is None:
            rnd = random.random()
        hx, hy, hz = s[0] / 2, s[1] / 2, s[2] / 2
        pts = []
        for z in (-hz, hz):
            for y in (-hy, hy):
                for x in (-hx, hx):
                    p = Vector((x, y, z))
                    if taper and z > 0:
                        p.x *= taper[0]
                        p.y *= taper[1]
                    if M is not None:
                        p = M @ p
                    pts.append(Vector(c) + p)
        b = len(self.v)
        self.v.extend(pts)
        quads = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
        for q in quads:
            vs = [pts[i] for i in q]
            n = (vs[1] - vs[0]).cross(vs[2] - vs[0])
            ax = max(range(3), key=lambda i: abs(n[i]))
            uv = [((p.y if ax == 0 else p.x), (p.y if ax == 2 else p.z)) for p in vs]
            self.face([b + i for i in q], mat, col, rnd, uv)

    def quad(self, pts, mat=0, col=(1, 1, 1, 1), rnd=0.0, uv=None):
        b = len(self.v)
        self.v.extend([Vector(p) for p in pts])
        self.face(list(range(b, b + len(pts))), mat, col, rnd, uv)

    def build(self, name, mats, bevel=0.0, seg=2, smooth=False, shadow=True):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in self.v], [], self.f)
        me.polygons.foreach_set("material_index", self.mi)
        a = me.attributes.new("col", "FLOAT_COLOR", "FACE")
        a.data.foreach_set("color", [c for col in self.col for c in col])
        r = me.attributes.new("rnd", "FLOAT", "FACE")
        r.data.foreach_set("value", self.rnd)
        uvl = me.uv_layers.new(name="UVMap")
        flat = [c for uv in self.uv for p in uv for c in p]
        uvl.data.foreach_set("uv", flat)
        if smooth:
            me.polygons.foreach_set("use_smooth", [True] * len(self.f))
        me.update()
        ob = bpy.data.objects.new(name, me)
        for m in mats:
            me.materials.append(m)
        if bevel:
            mod = ob.modifiers.new("bevel", "BEVEL")
            mod.width = bevel
            mod.segments = seg
            mod.limit_method = "ANGLE"
        if not shadow:
            ob.visible_shadow = False
        return link(ob)


def rot(rx=0, ry=0, rz=0):
    return Euler((rx, ry, rz), "XYZ").to_matrix()


# ---------------------------------------------------------------------------
# Materialen (Principled BSDF + procedurele texturen)
# ---------------------------------------------------------------------------

class NT:
    """Klein hulpje om node-bomen op te bouwen."""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        self.m.use_nodes = True
        self.t = self.m.node_tree
        self.t.nodes.clear()
        self.out = self.n("ShaderNodeOutputMaterial")
        self.bsdf = self.n("ShaderNodeBsdfPrincipled")
        self.l(self.bsdf, "BSDF", self.out, "Surface")

    def n(self, kind, **kw):
        node = self.t.nodes.new(kind)
        for k, v in kw.items():
            if k.startswith("i_"):
                node.inputs[k[2:].replace("_", " ")].default_value = v
            else:
                setattr(node, k, v)
        return node

    def l(self, a, ao, b, bi):
        self.t.links.new(a.outputs[ao], b.inputs[bi])

    def set(self, **kw):
        for k, v in kw.items():
            self.bsdf.inputs[k.replace("_", " ")].default_value = v
        return self

    def coord(self, kind="Object"):
        tc = self.n("ShaderNodeTexCoord")
        return tc, kind

    def noise(self, scale, detail=4, rough=0.55, vec=None, scale_vec=None, dim="3D"):
        nz = self.n("ShaderNodeTexNoise", noise_dimensions=dim)
        nz.inputs["Scale"].default_value = scale
        nz.inputs["Detail"].default_value = detail
        nz.inputs["Roughness"].default_value = rough
        src = vec
        if src is None:
            tc = self.n("ShaderNodeTexCoord")
            src = (tc, "Object")
        if scale_vec is not None:
            mp = self.n("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = scale_vec
            self.t.links.new(src[0].outputs[src[1]], mp.inputs["Vector"])
            src = (mp, "Vector")
        self.t.links.new(src[0].outputs[src[1]], nz.inputs["Vector"])
        return nz

    def bump(self, height_sock, strength, distance=0.002, normal=None):
        b = self.n("ShaderNodeBump")
        b.inputs["Strength"].default_value = strength
        b.inputs["Distance"].default_value = distance
        self.t.links.new(height_sock, b.inputs["Height"])
        if normal is not None:
            self.t.links.new(normal, b.inputs["Normal"])
        return b

    def ramp(self, sock, a, b, ca=(0, 0, 0, 1), cb=(1, 1, 1, 1)):
        r = self.n("ShaderNodeValToRGB")
        r.color_ramp.elements[0].position = a
        r.color_ramp.elements[0].color = ca
        r.color_ramp.elements[1].position = b
        r.color_ramp.elements[1].color = cb
        self.t.links.new(sock, r.inputs["Fac"])
        return r

    def mix(self, fac, c1, c2, blend="MIX"):
        m = self.n("ShaderNodeMixRGB", blend_type=blend)
        for sock, v in (("Fac", fac), ("Color1", c1), ("Color2", c2)):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, m.inputs[sock])
            else:
                m.inputs[sock].default_value = v
        return m

    def math(self, op, a, b=0.0):
        m = self.n("ShaderNodeMath", operation=op)
        for i, v in enumerate((a, b)):
            if isinstance(v, bpy.types.NodeSocket):
                self.t.links.new(v, m.inputs[i])
            else:
                m.inputs[i].default_value = v
        return m

    def attr(self, name):
        return self.n("ShaderNodeAttribute", attribute_type="GEOMETRY", attribute_name=name)


_mats = {}


def cached(key, fn):
    if key not in _mats:
        _mats[key] = fn()
    return _mats[key]


def offset_coord(nt, amount=7.0):
    """Object-coördinaten + per-vlak toevalsgetal: elke steen/tegel een eigen stukje textuur."""
    tc = nt.n("ShaderNodeTexCoord")
    rnd = nt.attr("rnd")
    add = nt.n("ShaderNodeVectorMath", operation="ADD")
    sc = nt.n("ShaderNodeVectorMath", operation="SCALE")
    sc.inputs["Scale"].default_value = amount
    nt.l(rnd, "Fac", sc, 0)
    nt.l(tc, "Object", add, 0)
    nt.l(sc, "Vector", add, 1)
    return (add, "Vector")


def mat_brick():
    """Baksteen: kleur per steen uit attribuut 'col', vlekkerig, zandkorrel en putjes."""
    def mk():
        nt = NT("baksteen")
        co = offset_coord(nt)
        col = nt.attr("col")
        mott = nt.noise(9, 5, 0.6, vec=co)
        fine = nt.noise(180, 3, 0.7, vec=co)
        r1 = nt.ramp(mott.outputs["Fac"], 0.3, 0.75, (0.72, 0.7, 0.68, 1), (1.08, 1.05, 1.0, 1))
        c1 = nt.mix(1.0, col.outputs["Color"], r1.outputs["Color"], "MULTIPLY")
        r2 = nt.ramp(fine.outputs["Fac"], 0.35, 0.7, (0.8, 0.8, 0.8, 1), (1.05, 1.05, 1.05, 1))
        c2 = nt.mix(1.0, c1.outputs["Color"], r2.outputs["Color"], "MULTIPLY")
        # donkere puntjes (ijzerhoudende korrels)
        dots = nt.n("ShaderNodeTexVoronoi")
        dots.inputs["Scale"].default_value = 260
        nt.t.links.new(co[0].outputs[co[1]], dots.inputs["Vector"])
        dr = nt.ramp(dots.outputs["Distance"], 0.04, 0.12, (0.45, 0.4, 0.38, 1), (1, 1, 1, 1))
        c3 = nt.mix(1.0, c2.outputs["Color"], dr.outputs["Color"], "MULTIPLY")
        nt.l(c3, "Color", nt.bsdf, "Base Color")
        h = nt.math("ADD", nt.math("MULTIPLY", fine.outputs["Fac"], 0.6).outputs[0], nt.math("MULTIPLY", dots.outputs["Distance"], 1.5).outputs[0])
        b = nt.bump(h.outputs[0], 0.35, 0.002)
        nt.l(b, "Normal", nt.bsdf, "Normal")
        rr = nt.ramp(fine.outputs["Fac"], 0.3, 0.7, (0.78, 0.78, 0.78, 1), (0.95, 0.95, 0.95, 1))
        nt.l(rr, "Color", nt.bsdf, "Roughness")
        nt.set(Specular_IOR_Level=0.35)
        return nt.m
    return cached("brick", mk)


def mat_mortar(hexs="#a8a194"):
    def mk():
        nt = NT("voeg")
        n1 = nt.noise(300, 3, 0.8)
        n2 = nt.noise(14, 4, 0.6)
        base = srgb(hexs)
        r = nt.ramp(n1.outputs["Fac"], 0.3, 0.75, tuple(x * 0.7 for x in base[:3]) + (1,), tuple(min(1, x * 1.18) for x in base[:3]) + (1,))
        r2 = nt.ramp(n2.outputs["Fac"], 0.3, 0.8, (0.85, 0.85, 0.85, 1), (1.05, 1.05, 1.05, 1))
        c = nt.mix(1.0, r.outputs["Color"], r2.outputs["Color"], "MULTIPLY")
        nt.l(c, "Color", nt.bsdf, "Base Color")
        b = nt.bump(n1.outputs["Fac"], 0.6, 0.002)
        nt.l(b, "Normal", nt.bsdf, "Normal")
        nt.set(Roughness=0.96, Specular_IOR_Level=0.3)
        return nt.m
    return cached("mortar" + hexs, mk)


def mat_paint(hexs, direction="z", wet=False, old=False, rough=None):
    """Lak op hout. direction: richting van de kwaststreken ('x', 'y' of 'z')."""
    key = f"paint{hexs}{direction}{wet}{old}{rough}"

    def mk():
        nt = NT(f"lak {hexs}")
        sv = {"x": (1.5, 70, 70), "y": (70, 1.5, 70), "z": (70, 70, 1.5)}[direction]
        streak = nt.noise(1.0, 6, 0.65, scale_vec=sv)
        peel = nt.noise(600, 2, 0.5)
        h = nt.math("ADD", nt.math("MULTIPLY", streak.outputs["Fac"], 1.0).outputs[0], nt.math("MULTIPLY", peel.outputs["Fac"], 0.25).outputs[0])
        b = nt.bump(h.outputs[0], 0.18 if wet else 0.12, 0.0015)
        col = srgb(hexs)
        if old:
            # krijtend, met haarscheurtjes en wat vuil
            vor = nt.n("ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE")
            vor.inputs["Scale"].default_value = 45
            vor.inputs["Randomness"].default_value = 0.9
            tc = nt.n("ShaderNodeTexCoord")
            mp = nt.n("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = {"x": (0.35, 1, 1), "y": (1, 0.35, 1), "z": (1, 1, 0.35)}[direction]
            nt.l(tc, "Object", mp, "Vector")
            nt.l(mp, "Vector", vor, "Vector")
            crack = nt.ramp(vor.outputs["Distance"], 0.0, 0.012, (0, 0, 0, 1), (1, 1, 1, 1))
            # scheurtjes alleen plaatselijk (niet als netwerk over alles)
            pm = nt.noise(4.0, 3, 0.5)
            pmr = nt.ramp(pm.outputs["Fac"], 0.58, 0.68, (0, 0, 0, 1), (1, 1, 1, 1))
            cf = nt.math("MULTIPLY", nt.math("SUBTRACT", 1.0, crack.outputs["Color"]).outputs[0], pmr.outputs["Color"])
            cf = nt.math("MULTIPLY", cf.outputs[0], 0.45)
            dirt = nt.noise(6, 5, 0.6)
            dr = nt.ramp(dirt.outputs["Fac"], 0.35, 0.75, (0.86, 0.84, 0.79, 1), (1.0, 1.0, 0.99, 1))
            c1 = nt.mix(1.0, col, dr.outputs["Color"], "MULTIPLY")
            c2 = nt.mix(cf.outputs[0], c1.outputs["Color"], (0.42, 0.37, 0.3, 1))
            nt.l(c2, "Color", nt.bsdf, "Base Color")
            hh = nt.math("SUBTRACT", h.outputs[0], cf.outputs[0])
            b = nt.bump(hh.outputs[0], 0.2, 0.0015)
            nt.set(Roughness=rough or 0.55)
        else:
            nt.set(Base_Color=col, Roughness=rough or (0.13 if wet else 0.28))
            rr = nt.ramp(streak.outputs["Fac"], 0.2, 0.8, (0.8, 0.8, 0.8, 1), (1.2, 1.2, 1.2, 1))
            rm = nt.math("MULTIPLY", rr.outputs["Color"], rough or (0.13 if wet else 0.28))
            nt.l(rm, "Value", nt.bsdf, "Roughness")
            if wet:
                nt.set(Coat_Weight=0.5, Coat_Roughness=0.05)
        nt.l(b, "Normal", nt.bsdf, "Normal")
        return nt.m
    return cached(key, mk)


def mat_simple(name, hexs, rough=0.5, metal=0.0, **kw):
    def mk():
        nt = NT(name)
        nt.set(Base_Color=srgb(hexs), Roughness=rough, Metallic=metal, **kw)
        return nt.m
    return cached(name + hexs + str(rough) + str(metal), mk)


def mat_metal(hexs="#c9ccce", rough=0.3):
    def mk():
        nt = NT("metaal")
        n = nt.noise(1.0, 4, 0.6, scale_vec=(400, 400, 4))
        rr = nt.ramp(n.outputs["Fac"], 0.3, 0.7, (rough * 0.8,) * 3 + (1,), (rough * 1.3,) * 3 + (1,))
        nt.l(rr, "Color", nt.bsdf, "Roughness")
        nt.set(Base_Color=srgb(hexs), Metallic=1.0)
        return nt.m
    return cached("metal" + hexs + str(rough), mk)


def mat_glass():
    def mk():
        nt = NT("glas")
        nt.set(Base_Color=(1, 1, 1, 1), Roughness=0.0, IOR=1.52, Transmission_Weight=1.0)
        # dun vensterglas: schaduw- en diffuse stralen gaan er (licht getint) doorheen,
        # zodat het interieur daglicht krijgt; de camera ziet echte reflectie + breking
        lp = nt.n("ShaderNodeLightPath")
        mx = nt.math("MAXIMUM", lp.outputs["Is Shadow Ray"], lp.outputs["Is Diffuse Ray"])
        tr = nt.n("ShaderNodeBsdfTransparent")
        tr.inputs["Color"].default_value = (0.86, 0.9, 0.88, 1)
        ms = nt.n("ShaderNodeMixShader")
        out = nt.t.nodes["Material Output"]
        nt.l(mx, 0, ms, 0)
        nt.l(nt.bsdf, 0, ms, 1)
        nt.l(tr, 0, ms, 2)
        nt.l(ms, 0, out, "Surface")
        return nt.m
    return cached("glass", mk)


def mat_bluestone():
    def mk():
        nt = NT("hardsteen")
        n = nt.noise(5, 6, 0.6)
        f = nt.noise(1.0, 3, 0.6, scale_vec=(900, 900, 15))
        sp = nt.n("ShaderNodeTexVoronoi")
        sp.inputs["Scale"].default_value = 90
        r = nt.ramp(n.outputs["Fac"], 0.25, 0.8, srgb("#2e3236"), srgb("#5c6166"))
        spr = nt.ramp(sp.outputs["Distance"], 0.03, 0.09, (2.0, 2.0, 2.0, 1), (1, 1, 1, 1))
        c = nt.mix(1.0, r.outputs["Color"], spr.outputs["Color"], "MULTIPLY")
        nt.l(c, "Color", nt.bsdf, "Base Color")
        fh = nt.math("ADD", f.outputs["Fac"], nt.math("MULTIPLY", n.outputs["Fac"], 0.6).outputs[0])
        b = nt.bump(fh.outputs[0], 0.45, 0.0015)
        nt.l(b, "Normal", nt.bsdf, "Normal")
        rr = nt.ramp(n.outputs["Fac"], 0.3, 0.7, (0.5, 0.5, 0.5, 1), (0.72, 0.72, 0.72, 1))
        nt.l(rr, "Color", nt.bsdf, "Roughness")
        return nt.m
    return cached("bluestone", mk)


def mat_tile():
    """Grijze betontegel: kleur per tegel uit 'col', grind-structuur, vuil."""
    def mk():
        nt = NT("betontegel")
        co = offset_coord(nt, 5)
        col = nt.attr("col")
        g = nt.noise(220, 3, 0.75, vec=co)
        m = nt.noise(6, 5, 0.6, vec=co)
        r1 = nt.ramp(g.outputs["Fac"], 0.3, 0.72, (0.75, 0.75, 0.75, 1), (1.12, 1.12, 1.12, 1))
        r2 = nt.ramp(m.outputs["Fac"], 0.3, 0.75, (0.82, 0.82, 0.8, 1), (1.03, 1.03, 1.03, 1))
        c = nt.mix(1.0, nt.mix(1.0, col.outputs["Color"], r1.outputs["Color"], "MULTIPLY").outputs["Color"], r2.outputs["Color"], "MULTIPLY")
        nt.l(c, "Color", nt.bsdf, "Base Color")
        b = nt.bump(g.outputs["Fac"], 0.4, 0.0015)
        nt.l(b, "Normal", nt.bsdf, "Normal")
        nt.set(Roughness=0.9, Specular_IOR_Level=0.35)
        return nt.m
    return cached("tile", mk)


def mat_brick_tex(hexs="#7d3b2b"):
    """Baksteen als Brick Texture (voor zijgevels/neggen die niet van dichtbij te zien zijn)."""
    def mk():
        nt = NT("baksteen-textuur")
        tc = nt.n("ShaderNodeTexCoord")
        # box-projectie: gebruik x+y horizontaal, z verticaal
        sep = nt.n("ShaderNodeSeparateXYZ")
        nt.l(tc, "Object", sep, "Vector")
        u = nt.math("ADD", sep.outputs["X"], sep.outputs["Y"])
        cmb = nt.n("ShaderNodeCombineXYZ")
        nt.l(u, "Value", cmb, "X")
        nt.l(sep, "Z", cmb, "Y")
        br = nt.n("ShaderNodeTexBrick", offset=0.5, squash=1.0)
        br.inputs["Color1"].default_value = srgb(hexs)
        br.inputs["Color2"].default_value = srgb("#5c2c22")
        br.inputs["Mortar"].default_value = srgb("#9c968a")
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Mortar Size"].default_value = 0.011
        br.inputs["Brick Width"].default_value = 0.222
        br.inputs["Row Height"].default_value = 0.0625
        br.inputs["Bias"].default_value = 0.0
        nt.l(cmb, "Vector", br, "Vector")
        n = nt.noise(60, 3, 0.6)
        r = nt.ramp(n.outputs["Fac"], 0.3, 0.7, (0.8, 0.8, 0.8, 1), (1.05, 1.05, 1.05, 1))
        c = nt.mix(1.0, br.outputs["Color"], r.outputs["Color"], "MULTIPLY")
        nt.l(c, "Color", nt.bsdf, "Base Color")
        b = nt.bump(br.outputs["Fac"], 0.5, 0.004)
        nt.l(b, "Normal", nt.bsdf, "Normal")
        nt.set(Roughness=0.9)
        return nt.m
    return cached("bricktex" + hexs, mk)


def mat_roof():
    """Oud-Hollandse pannen: rijen, golvend profiel (bump), kleurvariatie per pan, wat mos."""
    def mk():
        nt = NT("dakpannen")
        tc = nt.n("ShaderNodeTexCoord")
        br = nt.n("ShaderNodeTexBrick", offset=0.0, squash=1.0)
        br.inputs["Color1"].default_value = srgb("#a8452a")
        br.inputs["Color2"].default_value = srgb("#7e3420")
        br.inputs["Mortar"].default_value = srgb("#3a1a10")
        br.inputs["Scale"].default_value = 1.0
        br.inputs["Mortar Size"].default_value = 0.004
        br.inputs["Brick Width"].default_value = 0.21
        br.inputs["Row Height"].default_value = 0.3
        nt.l(tc, "UV", br, "Vector")
        wave = nt.n("ShaderNodeTexWave", wave_type="BANDS", bands_direction="X")
        wave.inputs["Scale"].default_value = 1 / 0.21 / 2
        nt.l(tc, "UV", wave, "Vector")
        moss = nt.noise(3, 5, 0.6, vec=(tc, "UV"))
        mr = nt.ramp(moss.outputs["Fac"], 0.62, 0.75, (0, 0, 0, 1), (1, 1, 1, 1))
        c = nt.mix(mr.outputs["Color"], br.outputs["Color"], srgb("#5d5a3c"))
        nt.l(c, "Color", nt.bsdf, "Base Color")
        h = nt.math("ADD", wave.outputs["Fac"], nt.math("MULTIPLY", br.outputs["Fac"], -1.0).outputs[0])
        b = nt.bump(h.outputs[0], 0.7, 0.03)
        nt.l(b, "Normal", nt.bsdf, "Normal")
        nt.set(Roughness=0.7)
        return nt.m
    return cached("roof", mk)


def mat_image(name, img, rough=0.5, metal=0.0, rough_img=None, coat=0.0):
    nt = NT(name)
    tx = nt.n("ShaderNodeTexImage", image=img)
    nt.l(tx, "Color", nt.bsdf, "Base Color")
    if rough_img is not None:
        tr = nt.n("ShaderNodeTexImage", image=rough_img)
        tr.image.colorspace_settings.name = "Non-Color"
        nt.l(tr, "Color", nt.bsdf, "Roughness")
    else:
        nt.set(Roughness=rough)
    nt.set(Metallic=metal, Coat_Weight=coat)
    return nt.m


def mat_attr_color(name, rough=0.4, coat=0.0):
    """Kleur uit het per-vlak attribuut 'col' (kleurwaaier)."""
    nt = NT(name)
    a = nt.attr("col")
    nt.l(a, "Color", nt.bsdf, "Base Color")
    n = nt.noise(400, 2, 0.5)
    b = nt.bump(n.outputs["Fac"], 0.05, 0.001)
    nt.l(b, "Normal", nt.bsdf, "Normal")
    nt.set(Roughness=rough, Coat_Weight=coat, Coat_Roughness=0.2)
    return nt.m


def np_image(name, arr):
    """numpy (H, W, 3|4) in sRGB 0..1 -> Blender-image (onderste rij eerst)."""
    h, w = arr.shape[:2]
    if arr.shape[2] == 3:
        arr = np.concatenate([arr, np.ones((h, w, 1))], axis=2)
    img = bpy.data.images.new(name, w, h, alpha=False)
    img.pixels.foreach_set(np.flipud(arr).astype(np.float32).ravel())
    img.pack()
    return img


# ---------------------------------------------------------------------------
# Metselwerk en bestrating
# ---------------------------------------------------------------------------

BRICK_PALETTE = ["#7d3b2b", "#8a4431", "#6f3527", "#94503a", "#5f2e24", "#83402f", "#9b5a40", "#74382c", "#a3613f", "#6a3a30"]
DARK_PALETTE = ["#3f2a26", "#4a302a", "#352421", "#523631", "#40302c"]


def jitter_color(hexs, rng, dl=0.08):
    c = list(srgb(hexs))
    k = 1 + (rng.random() - 0.5) * 2 * dl
    return (c[0] * k, c[1] * k * (1 + (rng.random() - 0.5) * 0.06), c[2] * k, 1)


def brick_wall(name, x0, w, h, holes=(), wall_t=0.3, seed=1, plinth=0.5, palette=BRICK_PALETTE, mortar="#a8a194", z0=0.0, rollagen=True):
    """Gevel van losse stenen (waalformaat 210x100x50, voeg 12 mm) in halfsteensverband.
    holes: (x, z, w, h) relatief aan x0. Voegen liggen 7 mm terug."""
    rng = random.Random(seed)
    mb = MB()
    bw, bh, bd, px, pz = 0.21, 0.05, 0.1, 0.222, 0.0625
    sold = [(hx - 0.06, hx + hw + 0.06, hz + hh, hz + hh + 0.222) for hx, hz, hw, hh in holes] if rollagen else []

    def blocked(a, b, zc):
        for hx, hz, hw, hh in holes:
            if hz - 0.01 < zc < hz + hh + 0.01 and b > hx and a < hx + hw:
                return (hx, hx + hw)
        for sa, sb, za, zb in sold:
            if za < zc < zb and b > sa and a < sb:
                return (sa, sb)
        return None

    def pick(zc):
        pal = DARK_PALETTE if zc < plinth else palette
        c = jitter_color(pal[rng.randrange(len(pal))], rng)
        if zc >= plinth and rng.random() < 0.06:
            c = tuple(x * 0.55 for x in c[:3]) + (1,)
        return c

    def add(a, b, zc):
        cx = x0 + (a + b) / 2 + (rng.random() - 0.5) * 0.002
        M = rot(0, (rng.random() - 0.5) * 0.008, (rng.random() - 0.5) * 0.01)
        mb.box((cx, bd / 2 + (rng.random() - 0.5) * 0.003, zc + (rng.random() - 0.5) * 0.002), (b - a, bd, bh), 0, pick(zc), rng.random(), M)

    rows = int((h - z0) / pz)
    for r in range(rows):
        zc = z0 + r * pz + pz / 2
        if zc + bh / 2 > h:
            break
        off = (r % 2) * px / 2
        k = math.floor((x0 - off) / px) - 1
        while k * px + off < x0 + w:
            a = max(k * px + off + 0.006, x0)
            b = min(k * px + off + 0.006 + bw, x0 + w)
            k += 1
            if b - a < 0.02:
                continue
            la, lb = a - x0, b - x0
            bl = blocked(la, lb, zc)
            if bl:
                for p, q in ((la, min(lb, bl[0] - 0.006)), (max(la, bl[1] + 0.006), lb)):
                    if q - p > 0.02 and not blocked(p, q, zc):
                        add(p, q, zc)
                continue
            add(la, lb, zc)
    # rollagen: staande stenen boven de openingen
    for sa, sb, za, _ in sold:
        n = round((sb - sa) / 0.0625)
        step = (sb - sa) / n
        for i in range(n):
            mb.box((x0 + sa + step * (i + 0.5), bd / 2 - 0.004, za + 0.006 + bw / 2), (bh, bd, bw), 0, pick(1), rng.random(),
                   rot(0, (rng.random() - 0.5) * 0.01, 0))
    ob = mb.build(name, [mat_brick()], bevel=0.0045, seg=2)
    # voegwerk: wand 7 mm achter het steenvlak, met gaten
    mm = MB()
    xs = sorted({0.0, w} | {v for hx, hz, hw, hh in holes for v in (hx, hx + hw)})
    zs = sorted({z0, h} | {v for hx, hz, hw, hh in holes for v in (hz, hz + hh)})
    for i in range(len(xs) - 1):
        for j in range(len(zs) - 1):
            cxm, czm = (xs[i] + xs[i + 1]) / 2, (zs[j] + zs[j + 1]) / 2
            if any(hx <= cxm <= hx + hw and hz <= czm <= hz + hh for hx, hz, hw, hh in holes):
                continue
            mm.box((x0 + cxm, 0.007 + (wall_t - 0.007) / 2, czm), (xs[i + 1] - xs[i], wall_t - 0.007, zs[j + 1] - zs[j]), 0, (1, 1, 1, 1), 0)
    mm.build(name + "-voeg", [mat_mortar(mortar)])
    # neggekanten
    if holes:
        ng = MB()
        for hx, hz, hw, hh in holes:
            ng.box((x0 + hx + 0.005, 0.05, hz + hh / 2), (0.01, 0.1, hh))
            ng.box((x0 + hx + hw - 0.005, 0.05, hz + hh / 2), (0.01, 0.1, hh))
            ng.box((x0 + hx + hw / 2, 0.05, hz + hh - 0.005), (hw, 0.1, 0.01))
        ng.build(name + "-neg", [mat_brick_tex()])
    return ob


def tile_paving(name, x0, x1, y0, y1, tile=0.3, z=0.0, seed=3, base=(0.56, 0.54, 0.5), joint=0.005):
    """Losse betontegels 30x30 (licht scheef, iets verzakt) op een zandbed."""
    rng = random.Random(seed)
    mb = MB()
    x = x0
    while x < x1 - 0.01:
        y = y0
        while y < y1 - 0.01:
            v = (rng.random() - 0.5) * 0.12
            col = tuple(srgb("#%02x%02x%02x" % tuple(int(max(0, min(1, c + v)) * 255) for c in base))[:3]) + (1,)
            M = rot((rng.random() - 0.5) * 0.008, (rng.random() - 0.5) * 0.008, (rng.random() - 0.5) * 0.006)
            mb.box((x + tile / 2, y + tile / 2, z - 0.0225 + (rng.random() - 0.5) * 0.004), (tile - joint, tile - joint, 0.045), 0, col, rng.random(), M)
            y += tile
        x += tile
    ob = mb.build(name, [mat_tile()], bevel=0.004, seg=2)
    sand = MB()
    sand.box(((x0 + x1) / 2, (y0 + y1) / 2, z - 0.03), (x1 - x0, y1 - y0, 0.03))
    sand.build(name + "-zand", [mat_mortar("#7f7666")])
    return ob


# ---------------------------------------------------------------------------
# Ramen, deuren en een jaren-30 woningblok
# ---------------------------------------------------------------------------

def window(frames, glass_mb, room_mb, cx, z, w, h, cols=1, top_h=0.0, top_grid=(2, 2), reveal=0.09, lower_grid=None, frame_mat=0, sash_mat=0):
    """Raam in een opening (cx = midden, z = onderkant, gevel y=0). Voegt toe aan meshes.
    frames: MB voor kozijnhout; glass_mb: MB voor glas; room_mb: MB voor interieur."""
    fw, fd = 0.075, 0.11
    yf = reveal + fd / 2
    F = frames
    F.box((cx - w / 2 + fw / 2, yf, z + h / 2), (fw, fd, h), frame_mat)
    F.box((cx + w / 2 - fw / 2, yf, z + h / 2), (fw, fd, h), frame_mat)
    F.box((cx, yf, z + h - fw / 2), (w, fd, fw), frame_mat)
    F.box((cx, yf - 0.015, z + 0.035), (w, fd + 0.03, 0.07), frame_mat)
    low_top = h - top_h if top_h > 0 else h
    if top_h > 0:
        F.box((cx, yf, z + low_top - fw / 2), (w, fd, fw), frame_mat)
    inner_w = w - 2 * fw
    col_w = inner_w / cols
    for i in range(1, cols):
        F.box((cx - w / 2 + fw + i * col_w, yf, z + h / 2), (fw * 0.9, fd, h - fw), frame_mat)
    gy = reveal + fd * 0.55
    glass_mb.box((cx, gy, z + (h - fw + 0.07) / 2), (inner_w, 0.006, h - fw - 0.07))
    sw, sd = 0.055, 0.05
    sy = gy - sd / 2 - 0.004
    for i in range(cols):
        c = cx - w / 2 + fw + col_w * (i + 0.5)
        x0, x1 = c - col_w / 2 + 0.006, c + col_w / 2 - 0.006
        y0, y1 = 0.07, low_top - fw
        bw, bh = x1 - x0, y1 - y0
        F.box((x0 + sw / 2, sy, z + (y0 + y1) / 2), (sw, sd, bh), sash_mat)
        F.box((x1 - sw / 2, sy, z + (y0 + y1) / 2), (sw, sd, bh), sash_mat)
        F.box(((x0 + x1) / 2, sy, z + y1 - sw / 2), (bw, sd, sw), sash_mat)
        F.box(((x0 + x1) / 2, sy, z + y0 + sw * 0.65), (bw, sd, sw * 1.3), sash_mat)
        if lower_grid:
            gc, gr = lower_grid
            for a in range(1, gc):
                F.box((x0 + sw + (bw - 2 * sw) * a / gc, gy - 0.016, z + (y0 + y1) / 2), (0.024, 0.028, bh), sash_mat)
            for b in range(1, gr):
                F.box(((x0 + x1) / 2, gy - 0.016, z + y0 + sw + (bh - 2 * sw) * b / gr), (bw, 0.028, 0.024), sash_mat)
        if top_h > 0:
            ty0, ty1 = low_top, h - fw
            th = ty1 - ty0
            gc, gr = top_grid
            for a in range(1, gc):
                F.box((x0 + bw * a / gc, gy - 0.018, z + (ty0 + ty1) / 2), (0.024, 0.03, th), sash_mat)
            for b in range(1, gr):
                F.box(((x0 + x1) / 2, gy - 0.018, z + ty0 + th * b / gr), (bw, 0.03, 0.024), sash_mat)
    # interieur: kamer, vitrage (index 1), gordijnen (index 2)
    R = room_mb
    d = 1.6
    R.box((cx, gy + d + 0.3, z + h / 2), (w + 2.0, 0.05, h + 1.5), 0)
    R.box((cx - w / 2 - 0.6, gy + d / 2 + 0.3, z + h / 2), (0.05, d, h + 1.5), 0)
    R.box((cx + w / 2 + 0.6, gy + d / 2 + 0.3, z + h / 2), (0.05, d, h + 1.5), 0)
    R.box((cx, gy + d / 2 + 0.3, z - 0.7), (w + 2, d, 0.05), 3)
    R.box((cx, gy + d / 2 + 0.3, z + h + 0.75), (w + 2, d, 0.05), 0)
    R.box((cx, gy + 0.12, z + h * 0.42), (w, 0.004, h * 0.55), 1)
    cw = min(0.32, w * 0.2)
    for s in (-1, 1):
        R.box((cx + s * (w / 2 - cw / 2 + 0.03), gy + 0.2, z + h / 2), (cw, 0.06, h + 0.1), 2)
    # raamdorpelstenen (geglazuurd, aflopend)
    return (cx, reveal, z, w)


def sill(mb, cx, reveal, z, w):
    M = rot(-0.16, 0, 0)
    mb.box((cx, reveal / 2 - 0.035, z - 0.02), (w + 0.12, reveal + 0.07, 0.05), 0, M=M)


def door(frames, glass_mb, room_mb, stone_mb, cx, z, w, h, top_h=0.42, reveal=0.12, frame_mat=0, door_mat=1, metal_mat=2):
    fw, fd = 0.08, 0.12
    yf = reveal + fd / 2
    F = frames
    F.box((cx - w / 2 + fw / 2, yf, z + h / 2), (fw, fd, h), frame_mat)
    F.box((cx + w / 2 - fw / 2, yf, z + h / 2), (fw, fd, h), frame_mat)
    F.box((cx, yf, z + h - fw / 2), (w, fd, fw), frame_mat)
    leaf_top = h - top_h
    F.box((cx, yf, z + leaf_top - fw / 2), (w, fd, fw), frame_mat)
    inner_w = w - 2 * fw
    gy = yf + 0.01
    glass_mb.box((cx, gy, z + leaf_top + (top_h - fw) / 2), (inner_w, 0.006, top_h - fw))
    for a in (1, 2):
        F.box((cx - inner_w / 2 + inner_w * a / 3, gy - 0.02, z + leaf_top + (top_h - fw) / 2), (0.024, 0.03, top_h - fw), frame_mat)
    lw, lh, ld = inner_w - 0.01, leaf_top - fw - 0.01, 0.045
    ly = yf - 0.0
    lz = z + 0.005
    st = 0.11
    F.box((cx, ly + 0.006, lz + lh / 2), (lw, ld * 0.6, lh), door_mat)
    F.box((cx - lw / 2 + st / 2, ly, lz + lh / 2), (st, ld, lh), door_mat)
    F.box((cx + lw / 2 - st / 2, ly, lz + lh / 2), (st, ld, lh), door_mat)
    F.box((cx, ly, lz + lh - st / 2), (lw, ld, st), door_mat)
    F.box((cx, ly, lz + st * 0.8), (lw, ld, st * 1.6), door_mat)
    win_bottom = lh * 0.62
    F.box((cx, ly, lz + win_bottom - st * 0.4), (lw, ld, st * 0.8), door_mat)
    F.box((cx, ly, lz + lh * 0.36), (lw, ld, st * 0.8), door_mat)
    pw = lw - 2 * st
    for pa, pb in ((st * 1.6, lh * 0.36 - st * 0.4), (lh * 0.36 + st * 0.4, win_bottom - st * 0.8)):
        F.box((cx, ly + 0.002, lz + (pa + pb) / 2), (pw - 0.06, ld * 0.75, pb - pa - 0.06), door_mat)
    wy0, wy1 = win_bottom, lh - st
    glass_mb.box((cx, ly + 0.01, lz + (wy0 + wy1) / 2), (pw, 0.006, wy1 - wy0))
    F.box((cx, ly + 0.004, lz + (wy0 + wy1) / 2), (0.022, 0.03, wy1 - wy0), door_mat)
    F.box((cx, ly + 0.004, lz + (wy0 + wy1) / 2), (pw, 0.03, 0.022), door_mat)
    F.box((cx, ly - ld / 2 - 0.006, lz + lh * 0.36), (0.26, 0.012, 0.05), metal_mat)
    F.box((cx + lw / 2 - st * 0.55, ly - ld / 2 - 0.006, lz + lh * 0.47), (0.035, 0.012, 0.18), metal_mat)
    F.box((cx + lw / 2 - st * 0.55, ly - ld / 2 - 0.03, lz + lh * 0.47), (0.05, 0.03, 0.05), metal_mat)
    stone_mb.box((cx, reveal / 2 - 0.05, z - 0.04), (w + 0.1, reveal + 0.1, 0.08))
    R = room_mb
    R.box((cx, yf + 1.5, z + h / 2), (w + 1, 0.05, h + 0.5), 0)


def house_block(units, depth=8.2, eave_h=5.75, pitch=50.0, overhang=0.5, wall_t=0.3, fascia="#efe7d4", chimneys=(0.0,), seed=1, real_bricks=True):
    """Blok jaren-30 woningen met schilddak. units: [{width, door: 'L'|'R', frame, sash?, door_color?}]."""
    W = sum(u["width"] for u in units)
    x0 = -W / 2
    anchors = {"units": []}
    frames = MB()  # materiaalindex per kleur
    glass, room, stone, sills, misc = MB(), MB(), MB(), MB(), MB()
    paint_mats = []

    def pm(hexs, direction="z"):
        key = (hexs, direction)
        for i, k in enumerate(paint_mats):
            if k == key:
                return i
        paint_mats.append(key)
        return len(paint_mats) - 1

    metal_idx = None
    for idx, u in enumerate(units):
        w = u["width"]
        right = u["door"] == "R"
        L = (lambda t: t) if right else (lambda t: w - t)
        main_w, main_h, main_z, main_x = min(2.5, w * 0.42), 1.95, 0.8, L(w * 0.36)
        door_w, door_h, door_z, door_x = 1.05, 2.55, 0.18, L(w - 0.95)
        up1_w, up1_h, up_z, up1_x = 1.75, 1.4, 3.55, main_x
        up2_w, up2_h, up2_x = 0.85, 1.3, door_x
        holes = [(main_x - main_w / 2, main_z, main_w, main_h), (door_x - door_w / 2, door_z, door_w, door_h),
                 (up1_x - up1_w / 2, up_z, up1_w, up1_h), (up2_x - up2_w / 2, up_z + 0.1, up2_w, up2_h)]
        if real_bricks:
            brick_wall(f"gevel{idx}", x0, w, eave_h + 0.25, holes, wall_t, seed=seed * 10 + idx)
        fi = pm(u["frame"])
        si = pm(u.get("sash", u["frame"]))
        di = pm(u.get("door_color", u["frame"]))
        s = window(frames, glass, room, x0 + main_x, main_z, main_w, main_h, cols=3, top_h=0.5, top_grid=(3, 2), frame_mat=fi, sash_mat=si)
        sill(sills, *s)
        s = window(frames, glass, room, x0 + up1_x, up_z, up1_w, up1_h, cols=2, top_h=0.42, top_grid=(3, 2), frame_mat=fi, sash_mat=si)
        sill(sills, *s)
        s = window(frames, glass, room, x0 + up2_x, up_z + 0.1, up2_w, up2_h, cols=1, lower_grid=(2, 3), frame_mat=fi, sash_mat=si)
        sill(sills, *s)
        if metal_idx is None:
            metal_idx = -1
        door(frames, glass, room, stone, x0 + door_x, door_z, door_w, door_h, frame_mat=fi, door_mat=di, metal_mat=1000)
        # luifel
        misc.box((x0 + door_x, -0.31, door_z + door_h + 0.28), (door_w + 0.5, 0.62, 0.1), 0)
        frames.box((x0 + door_x, -0.31, door_z + door_h + 0.35), (door_w + 0.52, 0.64, 0.04), fi)
        anchors["units"].append({"x0": x0, "w": w, "main": (x0 + main_x, main_z, main_w, main_h), "door": (x0 + door_x, door_z, door_w, door_h)})
        x0 += w
    # beslag kreeg index 1000: vervang door een echte index achteraan
    mi_metal = len(paint_mats)
    frames.mi = [mi_metal if m == 1000 else m for m in frames.mi]
    mats = [mat_paint(h, d) for h, d in paint_mats] + [mat_metal("#c9a35a", 0.32)]
    frames.build("kozijnen", mats, bevel=0.003, seg=2)
    glass.build("glas", [mat_glass()], shadow=True)
    room.build("interieur", [mat_simple("kamer", "#8a8076", 0.9), mat_simple("vitrage", "#f1ede4", 0.9, Transmission_Weight=0.6, Alpha=0.35),
                             mat_simple("gordijn", "#8f7d64", 0.95), mat_simple("vloer", "#6a5440", 0.7)])
    stone.build("dorpels", [mat_bluestone()], bevel=0.004)
    sills.build("raamdorpels", [mat_simple("raamdorpelsteen", "#24272b", 0.18)], bevel=0.006)
    misc.build("luifels", [mat_simple("beton", "#cfc9bc", 0.85)], bevel=0.004)
    # zij- en achtergevels (textuur), dak
    side = MB()
    for sx in (-1, 1):
        side.box((sx * (W / 2 + wall_t / 2) - sx * wall_t / 2 + sx * 0.0, depth / 2, eave_h / 2), (wall_t, depth, eave_h))
    side.box((0, depth - wall_t / 2, eave_h / 2), (W, wall_t, eave_h))
    side.box((0, wall_t / 2, eave_h + 0.45), (W, wall_t, 0.9))
    side.build("zijgevels", [mat_brick_tex()])
    o = overhang
    yE = eave_h + 0.2
    yf, yb, xl, xr = -o, depth + o, -W / 2 - o, W / 2 + o
    run = (yb - yf) / 2
    rise = run * math.tan(math.radians(pitch))
    zr, ym = yE + rise, (yf + yb) / 2
    roof = MB()
    V = Vector

    def plane(pts, origin, udir, vdir):
        uv = [((p - origin).dot(udir), (p - origin).dot(vdir)) for p in pts]
        roof.quad(pts, 0, uv=uv)

    fV = V((0, run, rise)).normalized()
    plane([V((xl, yf, yE)), V((xr, yf, yE)), V((xr - run, ym, zr)), V((xl + run, ym, zr))], V((xl, yf, yE)), V((1, 0, 0)), fV)
    bV = V((0, -run, rise)).normalized()
    plane([V((xr, yb, yE)), V((xl, yb, yE)), V((xl + run, ym, zr)), V((xr - run, ym, zr))], V((xr, yb, yE)), V((-1, 0, 0)), bV)
    plane([V((xl, yb, yE)), V((xl, yf, yE)), V((xl + run, ym, zr))], V((xl, yb, yE)), V((0, -1, 0)), V((run, 0, rise)).normalized())
    plane([V((xr, yf, yE)), V((xr, yb, yE)), V((xr - run, ym, zr))], V((xr, yf, yE)), V((0, 1, 0)), V((-run, 0, rise)).normalized())
    rob = roof.build("dak", [mat_roof()])
    sol = rob.modifiers.new("dikte", "SOLIDIFY")
    sol.thickness = 0.06
    # boeidelen, overstek, goot
    fH, fT = 0.26, 0.035
    fas = MB()
    fz = eave_h + 0.2 - fH / 2 + 0.04
    fas.box((0, yf - fT / 2, fz), (xr - xl + 2 * fT, fT, fH))
    fas.box((0, yb + fT / 2, fz), (xr - xl + 2 * fT, fT, fH))
    fas.box((xl - fT / 2, ym, fz), (fT, yb - yf, fH))
    fas.box((xr + fT / 2, ym, fz), (fT, yb - yf, fH))
    sz = eave_h + 0.2 - fH + 0.05
    fas.box((0, -o / 2, sz), (xr - xl, o, 0.02))
    fas.box((xl + o / 2, depth / 2, sz), (o, depth, 0.02))
    fas.box((xr - o / 2, depth / 2, sz), (o, depth, 0.02))
    fas.build("boeidelen", [mat_paint(fascia, "x")], bevel=0.003)
    zinc = mat_metal("#a9adaf", 0.42)
    gut = MB()
    gr = 0.07
    gut.box((0, yf - fT - gr, yE - 0.03), (xr - xl + 0.2, 2 * gr, 2 * gr * 0.8))
    for sx in (-1, 1):
        gut.box((sx * (W / 2 + 0.12), -0.12, eave_h / 2), (0.08, 0.08, eave_h))
    gut.build("goot", [zinc], bevel=0.02, seg=3)
    ch = MB()
    for cx in chimneys:
        hgt = rise + 1.1
        ch.box((cx, ym + 0.2, yE + hgt / 2 + 0.1), (0.95, 0.62, hgt), 0)
        ch.box((cx, ym + 0.2, yE + hgt + 0.14), (1.12, 0.8, 0.09), 1)
    ch.build("schoorstenen", [mat_brick_tex(), mat_simple("afdekplaat", "#bdb7ad", 0.85)], bevel=0.005)
    anchors.update(W=W, depth=depth, eave_h=eave_h)
    return anchors


# ---------------------------------------------------------------------------
# Aankleding
# ---------------------------------------------------------------------------

def group(name, loc=(0, 0, 0), rz=0.0, rx=0.0, ry=0.0):
    e = bpy.data.objects.new(name, None)
    e.location = loc
    e.rotation_euler = (rx, ry, rz)
    return link(e)


def parent(ob, par):
    ob.parent = par
    return ob


def cylinder(name, r, h, seg=96, mat=None, z0=0.0, uv=True, caps=False, inward=False, r_top=None):
    mb = MB()
    rt = r if r_top is None else r_top
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        p = [(r * math.cos(a0), r * math.sin(a0), z0), (r * math.cos(a1), r * math.sin(a1), z0),
             (rt * math.cos(a1), rt * math.sin(a1), z0 + h), (rt * math.cos(a0), rt * math.sin(a0), z0 + h)]
        uvq = [(i / seg, 0), ((i + 1) / seg, 0), ((i + 1) / seg, 1), (i / seg, 1)]
        if inward:
            p, uvq = p[::-1], uvq[::-1]
        mb.quad(p, 0, uv=uvq)
    if caps:
        mb.quad([(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z0) for i in range(seg)][::-1], 0)
        mb.quad([(rt * math.cos(2 * math.pi * i / seg), rt * math.sin(2 * math.pi * i / seg), z0 + h) for i in range(seg)], 0)
    ob = mb.build(name, [mat] if mat else [], smooth=True)
    return ob


def disc(name, r, z, mat, seg=96, wobble=0.0):
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, radius=r, segments=seg)
    if wobble:
        bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=4, use_grid_fill=True)
    for v in bm.verts:
        v.co.z = z + (math.sin(v.co.length * 140) * wobble if wobble else 0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    me.materials.append(mat)
    for p in me.polygons:
        p.use_smooth = True
    return link(ob)


def torus(name, R, r, z, mat, arc=2 * math.pi, seg=96, mseg=12, rz=0.0):
    mb = MB()
    n = seg
    for i in range(n):
        for j in range(mseg):
            def P(ii, jj):
                a = arc * ii / n + rz
                b = 2 * math.pi * jj / mseg
                return ((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), z + r * math.sin(b))
            mb.quad([P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)], 0)
    return mb.build(name, [mat], smooth=True)


def drips_np(img, color, rng, n, max_len, wmin=14, wmax=40, top=0):
    """Verfdruppels vanaf rij 'top' naar beneden in een numpy-image (rij 0 = boven)."""
    H, W = img.shape[:2]
    yy, xx = np.mgrid[0:H, 0:W]
    for _ in range(n):
        cx = rng.random() * W
        ln = max_len * (0.25 + rng.random() * 0.75)
        wd = wmin + rng.random() * (wmax - wmin)
        t = np.clip((yy - top) / max(ln, 1), 0, 1)
        half = wd / 2 * (1 - 0.35 * t)
        m = (np.abs(xx - cx) < half) & (yy >= top) & (yy <= top + ln)
        m |= (xx - cx) ** 2 + (yy - top - ln) ** 2 < (wd * 0.48) ** 2
        img[m] = color
    return img


def paint_can(name, hexs, loc, rz=0.0, open_=True, seed=1, band=None, drip_n=5, fill=0.82, label="#f2efe8"):
    """Verfblik 2,5 l (Ø 17 cm, 19 cm hoog), neutraal etiket zonder merk, druppels langs de rand."""
    rng = random.Random(seed)
    g = group(name, loc, rz)
    r, h = 0.0865, 0.19
    pc = np.array(srgb_disp(hexs))
    W, H = 2048, 512
    img = np.ones((H, W, 3)) * np.array([0.73, 0.74, 0.74])
    noise = np.random.default_rng(seed).normal(0, 0.012, (H, W, 1))
    img += noise
    ly0, ly1 = int(H * 0.1), int(H * 0.87)
    img[ly0:ly1, :int(W * 0.975)] = np.array(srgb_disp(label))
    bc = np.array(srgb_disp(band or hexs))
    img[ly0 + int((ly1 - ly0) * 0.52):ly0 + int((ly1 - ly0) * 0.82), :int(W * 0.975)] = bc
    for k in range(3):
        img[ly0 + 40 + k * 26:ly0 + 52 + k * 26, int(W * 0.08):int(W * (0.26 - k * 0.04))] = 0.15
    for k in range(6):
        img[ly0 + 40 + k * 18:ly0 + 46 + k * 18, int(W * 0.5):int(W * 0.64)] = 0.45
    img[ly0 + int((ly1 - ly0) * 0.62):ly0 + int((ly1 - ly0) * 0.62) + 16, int(W * 0.08):int(W * 0.18)] = 0.95
    rough = np.ones((H, W, 3)) * 0.35
    rough[ly0:ly1, :int(W * 0.975)] = 0.6
    mask = np.zeros((H, W, 3))
    drips_np(mask, 1.0, random.Random(seed), drip_n, H * 0.55)
    img = np.where(mask > 0.5, pc, img)
    rough = np.where(mask > 0.5, 0.12, rough)
    tex = np_image(name + "-etiket", np.clip(img, 0, 1))
    rimg = np_image(name + "-ruw", rough)
    body = cylinder(name + "-romp", r, h, mat=mat_image(name + "-etiket", tex, rough_img=rimg, metal=0.0))
    parent(body, g)
    tin = mat_metal("#c4c7c9", 0.28)
    for z, rr in ((0.004, 0.0045), (h - 0.002, 0.0045), (h * 0.06, 0.002), (h * 0.95, 0.002)):
        parent(torus(name + "-rand", r, rr, z, tin), g)
    parent(disc(name + "-bodem", r, 0.001, tin), g)
    pmat = mat_simple("natte verf " + hexs, hexs, 0.06, Coat_Weight=1.0, Coat_Roughness=0.03)
    if open_:
        inner = cylinder(name + "-binnen", r - 0.002, h * (1 - fill), mat=tin, z0=h * fill, inward=True)
        parent(inner, g)
        surf = disc(name + "-verf", r - 0.002, h * fill, pmat, wobble=0.0005)
        parent(surf, g)
        parent(torus(name + "-lip", r - 0.0025, 0.0035, h - 0.001, pmat, arc=math.pi * (0.6 + rng.random() * 0.6), rz=rng.random() * 6), g)
    else:
        lid = cylinder(name + "-deksel", r - 0.004, 0.004, mat=tin, z0=h - 0.005, caps=True)
        parent(lid, g)
        parent(torus(name + "-groef", r - 0.012, 0.0025, h - 0.001, tin), g)
    # hengsel, neergeklapt
    mb = MB()
    hr = 0.0018
    pts = [Vector((math.sin(a) * (r + 0.004), math.cos(a) * (r + 0.004), h * 0.86)) for a in np.linspace(-math.pi / 2, math.pi / 2, 40)]
    for p, q in zip(pts[:-1], pts[1:]):
        d = q - p
        mb.box((p + q) / 2, (hr * 2, d.length, hr * 2), 0, M=Matrix.Rotation(math.atan2(-d.x, d.y), 3, "Z"))
    hd = mb.build(name + "-hengsel", [tin])
    hd.rotation_euler.z = rng.random() * math.pi
    parent(hd, g)
    return g, pmat


def srgb_disp(hexs):
    h = hexs.lstrip("#")
    return [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]


def can_lid(name, hexs, loc, rot_=(0, 0, 0)):
    g = group(name, loc)
    g.rotation_euler = rot_
    r = 0.0825
    tin = mat_metal("#c4c7c9", 0.28)
    parent(cylinder(name + "-schijf", r, 0.003, mat=tin, caps=True), g)
    parent(torus(name + "-rand", r - 0.006, 0.003, 0.003, tin), g)
    parent(disc(name + "-verf", r - 0.012, 0.0035, mat_simple("natte verf " + hexs, hexs, 0.06, Coat_Weight=1.0, Coat_Roughness=0.03)), g)
    return g


def brush(name, hexs, loc, rot_=(0, 0, 0), width=0.05, dip=0.5, seed=3):
    """Platte kwast: beuken steel (draaiprofiel), gekrompen bus, haren met verf in de punt.
    Lokaal: haren wijzen naar +z vanaf de bus (z=0)."""
    g = group(name, loc)
    g.rotation_euler = rot_
    bl, bt = 0.058, 0.014
    # haren: taps, met een tint-overgang naar de verfkleur (via object-z in het materiaal)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=8, use_grid_fill=True)
    rng = random.Random(seed)
    for v in bm.verts:
        t = v.co.z + 0.5
        v.co.x *= width * (1 + t * 0.04)
        v.co.y *= bt * (1 - t * 0.55)
        v.co.z = t * bl - abs(v.co.x / width * 2) ** 3 * 0.003 * t
        v.co.x += (rng.random() - 0.5) * 0.0015 * t
    me = bpy.data.meshes.new(name + "-haren")
    bm.to_mesh(me)
    bm.free()
    hob = link(bpy.data.objects.new(name + "-haren", me))
    nt = NT("kwasthaar " + hexs)
    tc = nt.n("ShaderNodeTexCoord")
    sep = nt.n("ShaderNodeSeparateXYZ")
    nt.l(tc, "Object", sep, "Vector")
    rr = nt.ramp(sep.outputs["Z"], bl * (1 - dip) - 0.004, bl * (1 - dip) + 0.004, (0, 0, 0, 1), (1, 1, 1, 1))
    strands = nt.noise(1.0, 3, 0.6, scale_vec=(2500, 2500, 20))
    sr = nt.ramp(strands.outputs["Fac"], 0.3, 0.7, srgb("#b89a6e"), srgb("#e2cfa8"))
    c = nt.mix(rr.outputs["Color"], sr.outputs["Color"], srgb(hexs))
    nt.l(c, "Color", nt.bsdf, "Base Color")
    rgh = nt.mix(rr.outputs["Color"], (0.55, 0.55, 0.55, 1), (0.12, 0.12, 0.12, 1))
    nt.l(rgh, "Color", nt.bsdf, "Roughness")
    b = nt.bump(strands.outputs["Fac"], 0.4, 0.0008)
    nt.l(b, "Normal", nt.bsdf, "Normal")
    me.materials.append(nt.m)
    parent(hob, g)
    fm = MB()
    fm.box((0, 0, -0.014), (width + 0.006, bt + 0.006, 0.032))
    fm.box((0, 0, -0.006), (width + 0.0075, bt + 0.0075, 0.002))
    fm.box((0, 0, -0.011), (width + 0.0075, bt + 0.0075, 0.002))
    parent(fm.build(name + "-bus", [mat_metal("#b9bcc0", 0.33)], bevel=0.002, seg=3), g)
    # steel
    prof = [(0.0, 0), (0.012, 0), (0.0115, -0.02), (0.0075, -0.05), (0.0072, -0.09), (0.0095, -0.13), (0.009, -0.15), (0.004, -0.158), (0.0, -0.159)]
    bm = bmesh.new()
    vs = [bm.verts.new((x, 0, y - 0.03)) for x, y in prof]
    es = [bm.edges.new((a, b)) for a, b in zip(vs[:-1], vs[1:])]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=48, use_merge=True)
    for v in bm.verts:
        v.co.x *= width / 0.05 * 1.25
        v.co.y *= 0.75
    me = bpy.data.meshes.new(name + "-steel")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    nt = NT("beuken steel")
    grain = nt.noise(1.0, 5, 0.6, scale_vec=(60, 60, 3))
    gr = nt.ramp(grain.outputs["Fac"], 0.35, 0.65, srgb("#a0623a"), srgb("#c48a58"))
    nt.l(gr, "Color", nt.bsdf, "Base Color")
    nt.set(Roughness=0.3, Coat_Weight=0.6, Coat_Roughness=0.15)
    me.materials.append(nt.m)
    parent(link(bpy.data.objects.new(name + "-steel", me)), g)
    return g


def tape_roll(name, loc, rot_=(0, 0, 0), ro=0.047, ri=0.037, w=0.048, hexs="#e6d9a8"):
    g = group(name, loc)
    g.rotation_euler = rot_
    prof = [(ri, -w / 2), (ro - 0.0012, -w / 2), (ro, -w / 2 + 0.0012), (ro, w / 2 - 0.0012), (ro - 0.0012, w / 2), (ri, w / 2), (ri - 0.004, w / 2), (ri - 0.004, -w / 2), (ri, -w / 2)]
    bm = bmesh.new()
    vs = [bm.verts.new((x, 0, y)) for x, y in prof]
    es = [bm.edges.new((a, b)) for a, b in zip(vs[:-1], vs[1:])]
    bmesh.ops.spin(bm, geom=vs + es, cent=(0, 0, 0), axis=(0, 0, 1), angle=2 * math.pi, steps=96, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    nt = NT("schilderstape")
    n = nt.noise(1.0, 4, 0.6, scale_vec=(30, 30, 600))
    rings = nt.n("ShaderNodeTexWave", wave_type="RINGS")
    rings.inputs["Scale"].default_value = 900
    rr = nt.ramp(rings.outputs["Fac"], 0.0, 1.0, (0.88, 0.86, 0.8, 1), (1, 1, 1, 1))
    c = nt.mix(1.0, srgb(hexs), rr.outputs["Color"], "MULTIPLY")
    nt.l(c, "Color", nt.bsdf, "Base Color")
    b = nt.bump(n.outputs["Fac"], 0.3, 0.0005)
    nt.l(b, "Normal", nt.bsdf, "Normal")
    nt.set(Roughness=0.8)
    me.materials.append(nt.m)
    ob = link(bpy.data.objects.new(name + "-rol", me))
    parent(ob, g)
    return g


def tape_strip(name, length, loc, rot_=(0, 0, 0), w=0.025, hexs="#e6d9a8"):
    mb = MB()
    mb.box((0, 0, 0), (length, w, 0.0003))
    ob = mb.build(name, [mat_tape(hexs)])
    ob.location = loc
    ob.rotation_euler = rot_
    return ob


def mat_tape(hexs):
    def mk():
        nt = NT("tape")
        n = nt.noise(1.0, 4, 0.6, scale_vec=(4, 500, 4))
        b = nt.bump(n.outputs["Fac"], 0.3, 0.0004)
        nt.l(b, "Normal", nt.bsdf, "Normal")
        nt.set(Base_Color=srgb(hexs), Roughness=0.78, Subsurface_Weight=0.0)
        return nt.m
    return cached("tape" + hexs, mk)


def fan_deck(name, families, loc, rot_=(0, 0, 0), spread=1.5, sw=0.052, sl=0.27):
    """Kleurwaaier: strookjes (wit karton met 5 kleurvlakken), scharnier onderaan."""
    g = group(name, loc)
    g.rotation_euler = rot_
    n = len(families)
    mb = MB()
    white = (0.86, 0.85, 0.82, 1)
    for i, fam in enumerate(families):
        a = (i / (n - 1) - 0.5) * spread
        M = Matrix.Rotation(-a, 3, "Z")
        zoff = i * 0.0008
        # karton
        mb.box(M @ Vector((0, sl / 2 - 0.02, 0)), (sw, sl, 0.0007), 0, white, M=M)
        ch, gap, top = 0.042, 0.004, 0.006
        for k, hexs in enumerate(reversed(fam)):
            y1 = sl - 0.02 - top - k * (ch + gap)
            y0 = y1 - ch
            cy = (y0 + y1) / 2
            mb.box(M @ Vector((0, cy, 0.00037)), (sw - 0.008, ch, 0.00003), 1, srgb(hexs), M=M)
        for ob_ in mb.v[-16:]:
            ob_.z += zoff
    ob = mb.build(name + "-strookjes", [mat_attr_color("karton", 0.55), mat_attr_color("kleurvlak", 0.32, coat=0.2)], bevel=0.0003, seg=1)
    parent(ob, g)
    scr = cylinder(name + "-schroef", 0.0055, n * 0.0008 + 0.004, mat=mat_metal(), z0=-0.002, caps=True)
    parent(scr, g)
    return g


def drop_cloth(name, w, d, loc, rz=0.0, seed=4, hexs="#b3aa98", folds=1.0, spots=("#27352a", "#ece2cb", "#f4f1ea")):
    """Stucloper van katoen met plooien en verfspatten."""
    rng = np.random.default_rng(seed)
    nx, ny = int(w * 110), int(d * 110)
    xs = np.linspace(-w / 2, w / 2, nx)
    ys = np.linspace(-d / 2, d / 2, ny)
    X, Y = np.meshgrid(xs, ys)
    ph = rng.random(6) * 10
    Z = (np.sin(X * 3.1 + ph[0]) * np.sin(Y * 2.3 + ph[1]) * 0.012 + np.sin(X * 7.3 + Y * 2.1 + ph[2]) * 0.008) * folds
    ridge = np.maximum(0, np.sin(X * 5.5 + Y * 2.4 + ph[3] + np.sin(Y * 4 + ph[4]) * 1.5) - 0.6) ** 1.5 * 0.07 * folds
    Z = Z + ridge
    edge = np.minimum(np.minimum(X + w / 2, w / 2 - X), np.minimum(Y + d / 2, d / 2 - Y))
    Z += np.maximum(0, 0.05 - edge) * 0.3
    Z = np.maximum(Z, 0) + 0.003
    verts = np.stack([X, Y, Z], -1).reshape(-1, 3)
    faces = []
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i
            faces.append((a, a + 1, a + nx + 1, a + nx))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts.tolist(), [], faces)
    uvl = me.uv_layers.new()
    uv = np.stack([(X - X.min()), (Y - Y.min())], -1).reshape(-1, 2)
    loops = np.array([v for f in faces for v in f])
    uvl.data.foreach_set("uv", uv[loops].ravel())
    me.polygons.foreach_set("use_smooth", [True] * len(faces))
    # textuur: katoen met vlekken en spatten
    S = 2048
    img = np.ones((S, S, 3)) * np.array(srgb_disp(hexs))
    img *= 1 + np.random.default_rng(seed + 1).normal(0, 0.025, (S, S, 1))
    yy, xx = np.mgrid[0:S, 0:S]
    weave = (np.sin(xx * math.pi / 1.5) * np.sin(yy * math.pi / 1.5)) * 0.02
    img *= (1 + weave)[..., None]
    rr = random.Random(seed)
    for _ in range(60):
        cx, cy, rad = rr.random() * S, rr.random() * S, 30 + rr.random() * 160
        m = (xx - cx) ** 2 + (yy - cy) ** 2 < rad ** 2
        img[m] *= 0.95 + rr.random() * 0.04
    for _ in range(90):
        col = np.array(srgb_disp(spots[rr.randrange(len(spots))]))
        cx, cy, rad = rr.random() * S, rr.random() * S, 2 + rr.random() * 9
        m = (xx - cx) ** 2 + (yy - cy) ** 2 < rad ** 2
        for _ in range(4):
            ox, oy, r2 = cx + (rr.random() - 0.5) * rad * 5, cy + (rr.random() - 0.5) * rad * 5, rad * rr.random() * 0.45
            m |= (xx - ox) ** 2 + (yy - oy) ** 2 < r2 ** 2
        img[m] = col
    tex = np_image(name + "-katoen", np.clip(img, 0, 1))
    nt = NT("stucloper")
    tc = nt.n("ShaderNodeTexCoord")
    mp = nt.n("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (1 / max(w, d), 1 / max(w, d), 1)
    nt.l(tc, "UV", mp, "Vector")
    tx = nt.n("ShaderNodeTexImage", image=tex)
    nt.l(mp, "Vector", tx, "Vector")
    nt.l(tx, "Color", nt.bsdf, "Base Color")
    wv = nt.noise(1.0, 2, 0.5, vec=(tc, "UV"), scale_vec=(900, 900, 1))
    b = nt.bump(wv.outputs["Fac"], 0.25, 0.0008)
    nt.l(b, "Normal", nt.bsdf, "Normal")
    nt.set(Roughness=0.95, Sheen_Weight=0.3)
    me.materials.append(nt.m)
    ob = link(bpy.data.objects.new(name, me))
    sol = ob.modifiers.new("dikte", "SOLIDIFY")
    sol.thickness = 0.002
    ob.location = loc
    ob.rotation_euler.z = rz
    return ob


def tape_measure(name, length, loc, rz=0.0):
    g = group(name, loc, rz)
    mb = MB()
    mb.box((0, 0, 0.035), (0.072, 0.038, 0.07), 0)
    mb.box((-0.004, 0, 0.032), (0.074, 0.03, 0.05), 1)
    parent(mb.build(name + "-huis", [mat_simple("rolmaat geel", "#e8b31a", 0.35, Coat_Weight=0.4), mat_simple("rubber", "#1e1e1e", 0.75)], bevel=0.008, seg=3), g)
    W, H = 4096, 96
    img = np.ones((H, W, 3)) * np.array(srgb_disp("#f2c516"))
    pxm = W / length
    for mm in range(int(length * 1000) + 1):
        X = int(W - mm / 1000 * pxm)
        L = 0.55 if mm % 100 == 0 else 0.36 if mm % 10 == 0 else 0.24 if mm % 5 == 0 else 0.14
        img[:int(H * L), max(0, X - 1):X + 1] = 0.08
    tex = np_image(name + "-lint", img)
    bl = MB()
    bl.quad([(0.036, -0.0125, 0.004), (0.036 + length, -0.0125, 0.004), (0.036 + length, 0.0125, 0.004), (0.036, 0.0125, 0.004)], 0,
            uv=[(0, 0), (1, 0), (1, 1), (0, 1)])
    blade = bl.build(name + "-lint", [mat_image(name + "-lint", tex, rough=0.3, coat=0.6)])
    sol = blade.modifiers.new("d", "SOLIDIFY")
    sol.thickness = 0.0004
    parent(blade, g)
    return g


def roller_tray(name, hexs, loc, rz=0.0):
    g = group(name, loc, rz)
    L, W, H, t = 0.36, 0.26, 0.06, 0.003
    mb = MB()
    ang = math.atan2(H * 0.8, L)
    mb.box((0, 0, H * 0.4), (L / math.cos(ang), W, t), 0, M=rot(0, -ang, 0))
    for s in (-1, 1):
        mb.box((0, s * W / 2, H / 2), (L, t, H), 0)
        mb.box((0, s * (W / 2 + 0.004), H), (L + 0.02, 0.012, 0.006), 0)
    mb.box((-L / 2, 0, H / 2), (t, W, H), 0)
    mb.box((-L * 0.28, 0, 0.012), (L * 0.42, W - 0.01, 0.002), 1)
    parent(mb.build(name + "-bak", [mat_simple("kunststof", "#2a2b2d", 0.55), mat_simple("natte verf " + hexs, hexs, 0.06, Coat_Weight=1.0, Coat_Roughness=0.03)], bevel=0.0015), g)
    roll = cylinder(name + "-roller", 0.024, 0.18, mat=mat_roller(hexs), z0=-0.09, caps=True)
    roll.rotation_euler.x = math.pi / 2
    roll.location = (L * 0.18, 0, H * 0.55 + 0.028)
    parent(roll, g)
    wire = MB()
    pts = [Vector(p) for p in ((L * 0.18, 0.095, H * 0.55 + 0.028), (L * 0.18, 0.12, H * 0.55 + 0.028), (L * 0.3, 0.12, H * 0.55 + 0.09), (L * 0.45, 0.06, H * 0.55 + 0.12), (L * 0.62, 0.06, H * 0.55 + 0.16))]
    for p, q in zip(pts[:-1], pts[1:]):
        d = q - p
        M = d.to_track_quat("Z", "Y").to_matrix()
        wire.box((p + q) / 2, (0.007, 0.007, d.length + 0.004), 0, M=M)
    d = Vector((0.11, 0, 0.05))
    wire.box(pts[-1] + d / 2, (0.026, 0.026, d.length), 1, M=d.to_track_quat("Z", "Y").to_matrix())
    parent(wire.build(name + "-beugel", [mat_metal(), mat_simple("handvat", "#2a2b2d", 0.5)], bevel=0.003, seg=2), g)
    return g


def mat_roller(hexs):
    nt = NT("rollerhoes")
    n = nt.noise(800, 2, 0.6)
    r = nt.ramp(n.outputs["Fac"], 0.3, 0.7, (0.85, 0.85, 0.85, 1), (1.05, 1.05, 1.05, 1))
    c = nt.mix(1.0, srgb(hexs), r.outputs["Color"], "MULTIPLY")
    nt.l(c, "Color", nt.bsdf, "Base Color")
    b = nt.bump(n.outputs["Fac"], 0.6, 0.002)
    nt.l(b, "Normal", nt.bsdf, "Normal")
    nt.set(Roughness=0.85)
    return nt.m


def paint_drop(name, loc, r, mat):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=16, ring_count=8)
    ob = bpy.context.active_object
    ob.scale.z = 0.18
    ob.data.materials.append(mat)
    bpy.ops.object.shade_smooth()
    return ob


def street_opposite(y=-22.0, seed=7):
    """Grove 'overkant van de straat' achter de camera: spiegelt in het glas, vangt wat hemel weg."""
    rng = random.Random(seed)
    mb = MB()
    x = -40.0
    while x < 40:
        w = 5 + rng.random() * 2
        hgt = 7 + rng.random() * 3
        mb.box((x + w / 2, y - 4, hgt / 2), (w - 0.05, 8, hgt), 0)
        x += w
    mb.build("overkant", [mat_brick_tex("#7a3d2c")])
    for i in range(10):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=3 + rng.random() * 2.5, subdivisions=3, location=(-35 + i * 8 + rng.random() * 3, y + 3 + rng.random() * 2, 6 + rng.random() * 2))
        ob = bpy.context.active_object
        ob.data.materials.append(mat_leaf())
        mod = ob.modifiers.new("d", "DISPLACE")
        tx = bpy.data.textures.new("blad", "CLOUDS")
        tx.noise_scale = 0.8
        mod.texture = tx
        mod.strength = 1.2


def mat_leaf():
    def mk():
        nt = NT("blad")
        n = nt.noise(25, 5, 0.7)
        r = nt.ramp(n.outputs["Fac"], 0.3, 0.7, srgb("#1d2f14"), srgb("#4a6a2a"))
        nt.l(r, "Color", nt.bsdf, "Base Color")
        b = nt.bump(n.outputs["Fac"], 0.8, 0.05)
        nt.l(b, "Normal", nt.bsdf, "Normal")
        nt.set(Roughness=0.6, Subsurface_Weight=0.0)
        # tegenlicht door het blad
        tl = nt.n("ShaderNodeBsdfTranslucent")
        nt.l(r, "Color", tl, "Color")
        ms = nt.n("ShaderNodeMixShader")
        ms.inputs[0].default_value = 0.3
        out = nt.t.nodes["Material Output"]
        nt.l(nt.bsdf, 0, ms, 1)
        nt.l(tl, 0, ms, 2)
        nt.l(ms, 0, out, "Surface")
        return nt.m
    return cached("leaf", mk)


def tree(x, y, h, seed=1, crown=0.5):
    """Loofboom: stam + kroon uit veel kleine, verstoorde bladclusters (geen gladde bol)."""
    rng = random.Random(seed)
    R = h * crown * 0.5
    cz = h * 0.62
    mods = []
    for k in range(34):
        # punten in een afgeplatte ellipsoïde, dichter aan de buitenkant
        while True:
            v = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))
            if 0.35 < v.length <= 1.0:
                break
        r = R * rng.uniform(0.22, 0.34)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=4,
                                              location=(x + v.x * R, y + v.y * R, cz + v.z * R * 0.8))
        ob = bpy.context.active_object
        bpy.ops.object.shade_smooth()
        ob.data.materials.append(mat_leaf())
        m = ob.modifiers.new("d", "DISPLACE")
        tx = bpy.data.textures.get("blad") or bpy.data.textures.new("blad", "VORONOI")
        tx.noise_scale = 0.35
        m.texture = tx
        m.texture_coords = "GLOBAL"
        m.strength = r * 0.9
        m.mid_level = 0.6
    st = MB()
    st.box((x, y, cz * 0.5), (h * 0.035, h * 0.035, cz), taper=(0.6, 0.6))
    for k in range(4):
        a = rng.uniform(0, 2 * math.pi)
        L_ = R * 0.7
        st.box((x + math.cos(a) * L_ * 0.4, y + math.sin(a) * L_ * 0.4, cz * 0.95), (L_, h * 0.015, h * 0.015),
               M=rot(0, -0.6, a))
    st.build("stam", [mat_simple("schors", "#4d4237", 0.9)])


# ---------------------------------------------------------------------------
# Wereld, camera, renderen en nabewerking
# ---------------------------------------------------------------------------

def world(sun_dir, strength=1.0, clouds=0.5, dust=0.7, air=1.0):
    """Nishita-hemel met zon. sun_dir: richting náár de zon (x, y, z). Wolken alleen voor de camera."""
    sd = Vector(sun_dir).normalized()
    elev = math.asin(sd.z)
    rotz = math.atan2(sd.x, sd.y)  # Nishita: zon = (sin r, cos r) * cos(elevatie); getest met een paal
    w = bpy.data.worlds.new("hemel")
    bpy.context.scene.world = w
    w.use_nodes = True
    t = w.node_tree
    t.nodes.clear()
    out = t.nodes.new("ShaderNodeOutputWorld")
    sky = t.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_elevation = elev
    sky.sun_rotation = rotz
    sky.sun_size = math.radians(0.545)
    sky.air_density = air
    sky.dust_density = dust
    sky.ozone_density = 1.0
    sky.sun_intensity = 1.0
    bg = t.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength
    t.links.new(sky.outputs["Color"], bg.inputs["Color"])
    # wolken: alleen zichtbaar voor camerastralen, zodat de verlichting rustig blijft
    lp = t.nodes.new("ShaderNodeLightPath")
    tc = t.nodes.new("ShaderNodeTexCoord")
    sep = t.nodes.new("ShaderNodeSeparateXYZ")
    t.links.new(tc.outputs["Generated"], sep.inputs["Vector"])
    # richting -> vlak op hoogte: xy / (z + 0.08)
    div = t.nodes.new("ShaderNodeVectorMath")
    div.operation = "DIVIDE"
    t.links.new(tc.outputs["Generated"], div.inputs[0])
    zz = t.nodes.new("ShaderNodeMath")
    zz.operation = "ADD"
    zz.inputs[1].default_value = 0.08
    t.links.new(sep.outputs["Z"], zz.inputs[0])
    cmb = t.nodes.new("ShaderNodeCombineXYZ")
    for k in "XYZ":
        t.links.new(zz.outputs[0], cmb.inputs[k])
    t.links.new(cmb.outputs[0], div.inputs[1])
    nz = t.nodes.new("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 1.6
    nz.inputs["Detail"].default_value = 8
    nz.inputs["Roughness"].default_value = 0.6
    t.links.new(div.outputs[0], nz.inputs["Vector"])
    ramp = t.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.62 - clouds * 0.18
    ramp.color_ramp.elements[1].position = 0.78
    t.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    hz = t.nodes.new("ShaderNodeMapRange")
    hz.inputs["From Min"].default_value = 0.0
    hz.inputs["From Max"].default_value = 0.08
    t.links.new(sep.outputs["Z"], hz.inputs["Value"])
    m1 = t.nodes.new("ShaderNodeMath")
    m1.operation = "MULTIPLY"
    t.links.new(ramp.outputs["Color"], m1.inputs[0])
    t.links.new(hz.outputs["Result"], m1.inputs[1])
    m2 = t.nodes.new("ShaderNodeMath")
    m2.operation = "MULTIPLY"
    t.links.new(m1.outputs[0], m2.inputs[0])
    t.links.new(lp.outputs["Is Camera Ray"], m2.inputs[1])
    cloud = t.nodes.new("ShaderNodeBackground")
    cloud.inputs["Color"].default_value = (1, 1, 1, 1)
    cloud.inputs["Strength"].default_value = strength * 2.2
    mix = t.nodes.new("ShaderNodeMixShader")
    t.links.new(m2.outputs[0], mix.inputs["Fac"])
    t.links.new(bg.outputs[0], mix.inputs[1])
    t.links.new(cloud.outputs[0], mix.inputs[2])
    t.links.new(mix.outputs[0], out.inputs["Surface"])
    return w


def camera(pos, target, focal=35, fstop=8, focus=None, shift_y=0.0, level=False, res=(1600, 1100)):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("camera")
    cd.lens = focal
    cd.sensor_fit = "HORIZONTAL"
    cd.sensor_width = 36
    cd.shift_y = shift_y
    cd.clip_start = 0.03
    cd.clip_end = 500
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = fstop
    cd.dof.aperture_blades = 7
    cd.dof.aperture_rotation = math.radians(12)
    p, t = Vector(pos), Vector(target)
    cd.dof.focus_distance = focus if focus else (t - p).length
    ob = link(bpy.data.objects.new("camera", cd))
    ob.location = p
    d = t - p
    if level:
        d.z = 0
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    sc.camera = ob
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    return ob


def setup_render(samples=384, threads=3, exposure=0.0, look="AgX - Medium High Contrast"):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    cy = sc.cycles
    cy.device = "CPU"
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.02
    cy.use_denoising = True
    cy.denoiser = "OPENIMAGEDENOISE"
    cy.max_bounces = 6
    cy.diffuse_bounces = 3
    cy.glossy_bounces = 3
    cy.transmission_bounces = 6
    cy.caustics_reflective = False
    cy.caustics_refractive = False
    cy.blur_glossy = 0.5
    cy.sample_clamp_indirect = 8.0
    sc.render.threads_mode = "FIXED"
    sc.render.threads = threads
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    try:
        sc.view_settings.look = look
    except TypeError:
        pass
    sc.view_settings.exposure = exposure
    sc.render.dither_intensity = 1.0
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_depth = "8"
    sc.render.image_settings.color_mode = "RGB"


def _bilinear(ch, X, Y):
    H, W = ch.shape
    X = np.clip(X, 0, W - 1.001)
    Y = np.clip(Y, 0, H - 1.001)
    x0, y0 = X.astype(int), Y.astype(int)
    fx, fy = X - x0, Y - y0
    a, b, c, d = ch[y0, x0], ch[y0, x0 + 1], ch[y0 + 1, x0], ch[y0 + 1, x0 + 1]
    return (a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy


def postprocess(png, seed=1, grain=0.016, vignette=0.32, ca=0.0009, dist=0.01, warmth=0.0):
    """Nabewerking als in een camera, op het (AgX-)beeld: tonvervorming, chromatische
    aberratie, vignettering en fijne sensorruis."""
    img = bpy.data.images.load(png)
    W, H = img.size
    a = np.empty(W * H * 4, dtype=np.float32)
    img.pixels.foreach_get(a)
    a = a.reshape(H, W, 4)[..., :3].astype(np.float64)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float64)
    asp = W / H
    cx, cy = (xx / W - 0.5) * asp, (yy / H - 0.5)
    r2 = cx * cx + cy * cy
    out = np.empty_like(a)
    for i, k in enumerate((dist + ca, dist, dist - ca)):
        s = 1 + k * r2 - k * 0.3
        X = (cx * s / asp + 0.5) * W
        Y = (cy * s + 0.5) * H
        out[..., i] = _bilinear(a[..., i], X, Y)
    lin = np.where(out <= 0.04045, out / 12.92, ((out + 0.055) / 1.055) ** 2.4)
    rr = np.sqrt(r2) / math.sqrt(asp * asp * 0.25 + 0.25)
    v = 1 - vignette * rr ** 2.4
    lin *= v[..., None]
    if warmth:
        lin *= np.array([1 + warmth * 0.03, 1, 1 - warmth * 0.04])
    out = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(np.maximum(lin, 0), 1 / 2.4) - 0.055)
    g = np.random.default_rng(seed)
    lum = out.mean(axis=2, keepdims=True)
    n = g.normal(0, 1, (H, W, 1)) * grain * (0.6 + 0.7 * (1 - lum))
    n = n + g.normal(0, 1, (H, W, 3)) * grain * 0.25
    out = np.clip(out + n, 0, 1)
    bpy.data.images.remove(img)
    return out


def save_webps(arr, base, max_bytes=(260_000, 90_000, 30_000)):
    """Schrijft base-1600/800/400.webp naar fotos/renders (kwaliteit omlaag tot het past)."""
    H, W = arr.shape[:2]
    sc = bpy.context.scene
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    sc.view_settings.exposure = 0
    sc.render.image_settings.file_format = "WEBP"
    sc.render.image_settings.color_mode = "RGB"
    res = []
    for (w, h), mb in zip(((1600, 1100), (800, 550), (400, 275)), max_bytes):
        # verkleinen door blokken te middelen (1600 -> 800 -> 400 zijn hele factoren)
        f = W // w
        a = arr[:h * f, :w * f].reshape(h, f, w, f, 3).mean(axis=(1, 3)) if f > 1 else arr
        im = bpy.data.images.new(f"{base}-{w}", w, h, alpha=False)
        im.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1))], 2).astype(np.float32).ravel())
        path = os.path.join(OUT, f"{base}-{w}.webp")
        for q in (86, 82, 78, 74, 70, 66, 62):
            sc.render.image_settings.quality = q
            im.save_render(path, scene=sc)
            if os.path.getsize(path) <= mb:
                break
        res.append((path, q, os.path.getsize(path)))
    return res


def render_and_save(base, seed=1, post=None):
    sc = bpy.context.scene
    tmp = os.path.join(bpy.app.tempdir or "/tmp", f"{base}-render.png")
    sc.render.filepath = tmp
    bpy.ops.render.render(write_still=True)
    arr = postprocess(tmp, seed=seed, **(post or {}))
    keep = os.environ.get("TS_KEEP")
    if keep:
        os.makedirs(keep, exist_ok=True)
        import shutil
        shutil.copy(tmp, os.path.join(keep, f"{base}-raw.png"))
    return save_webps(arr, base)
