"""Blender Cycles-render voor de tool-renders van Topschilder (offerte, onderhoud, weer).

De scènes zelf (geometrie, procedurele texturen, camera) staan in renders/b-*.html
(three.js). Die worden als GLB + JSON geëxporteerd; dit script importeert ze, bouwt
licht en lucht op (Nishita-daghemel met zon, raamlicht; voor weer een achtergrondplaat
met volumetrische stapelwolken uit de three.js-shader, met dezelfde camera gerenderd),
zet een echte camera met scherptediepte neer, rendert met Cycles (pathtracing,
OpenImageDenoise, AgX) en doet daarna een lichte camera-nabewerking
(vignettering, kleurschifting, verscherping, sensorruis). Er wordt niets gedownload.

Stappen:
  1. B_THREE=<three@0.160> B_EXPORT=<map> python3 renders/b-server.py 8765
     headless Chrome op /renders/b-<scene>.html?export=1  -> <map>/tool-<scene>.glb/.json (+ -plaat.png)
  2. "/Applications/Blender 4.5.app/Contents/MacOS/Blender" -b --factory-startup -t 3 \
       --python renders/b-blender.py -- <scene> <exportmap> <uitvoermap> [samples] [procent]
     -> <uitvoermap>/tool-<scene>-{400,800,1600}.webp
"""
import json
import math
import os
import sys

import bpy
import numpy as np
from mathutils import Matrix, Vector

argv = sys.argv[sys.argv.index("--") + 1:]
SCENE = argv[0]
EXPORT = argv[1]
OUT = argv[2]
SAMPLES = int(argv[3]) if len(argv) > 3 else 512
PCT = int(argv[4]) if len(argv) > 4 else 100
NAME = f"tool-{SCENE}"
meta = json.load(open(os.path.join(EXPORT, NAME + ".json")))


def b(v):
    """three.js (Y omhoog) -> Blender (Z omhoog)."""
    return Vector((v[0], -v[2], v[1]))


def kelvin_rgb(T):
    T /= 100.0
    if T <= 66:
        r, g = 255, 99.47 * math.log(T) - 161.12
        bl = 0 if T <= 19 else 138.52 * math.log(T - 10) - 305.04
    else:
        r, g, bl = 329.7 * (T - 60) ** -0.1332, 288.12 * (T - 60) ** -0.0755, 255
    c = [max(0, min(255, x)) / 255 for x in (r, g, bl)]
    c = [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c]
    return (c[0] / c[1], 1.0, c[2] / c[1])


# ------------------------------------------------------------------ scène laden
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=os.path.join(EXPORT, NAME + ".glb"))
sc = bpy.context.scene

for m in bpy.data.materials:
    if not m.use_nodes:
        continue
    nt = m.node_tree
    for n in nt.nodes:
        if n.type == "BSDF_PRINCIPLED":
            # glTF zet specular op 0.5 (IOR 1.5): prima. Iets 'sheen' op stof/papier laten staan.
            n.inputs["Specular IOR Level"].default_value = 0.5
            # glTF-import zet sheen op 1.0: dat legt een witte waas over de tekst op papier
            if n.inputs["Sheen Weight"].default_value > 0.5:
                n.inputs["Sheen Weight"].default_value = 0.0
    # onverlichte materialen (doorkijk achter glas) mogen geen licht uitstralen dat de scène kleurt
    if "unlit" in m.name.lower() or any(n.type == "EMISSION" for n in nt.nodes):
        pass

# ------------------------------------------------------------------ camera
cm = meta["camera"]
cam_data = bpy.data.cameras.new("cam")
cam = bpy.data.objects.new("cam", cam_data)
sc.collection.objects.link(cam)
sc.camera = cam
q = cm["quaternion"]  # x, y, z, w in three.js
from mathutils import Quaternion  # noqa: E402

qt = Quaternion((q[3], q[0], q[1], q[2]))
fwd3 = qt @ Vector((0, 0, -1))
up3 = qt @ Vector((0, 1, 0))
fwd, up = b(fwd3), b(up3)
right = fwd.cross(up).normalized()
up = right.cross(fwd).normalized()
R = Matrix((right, up, -fwd)).transposed()
cam.matrix_world = Matrix.Translation(b(cm["position"])) @ R.to_4x4()
W, H = cm["W"], cm["H"]
view = cm["view"]
fullH = view["fullH"]
sensor_full = cm["sensorH"]
focal = (sensor_full / 2) / math.tan(math.radians(cm["fov"]) / 2)
cam_data.sensor_fit = "VERTICAL"
cam_data.sensor_height = sensor_full * H / fullH * 1000
cam_data.lens = focal * 1000
cam_data.shift_y = ((fullH - H) / 2 - view.get("y", 0)) / W
cam_data.clip_start = 0.01
cam_data.clip_end = 40000
if cm["fStop"]:
    cam_data.dof.use_dof = True
    cam_data.dof.focus_distance = cm["focus"]
    cam_data.dof.aperture_fstop = cm["fStop"]
    cam_data.dof.aperture_blades = 7
    cam_data.dof.aperture_rotation = 0.3

# ------------------------------------------------------------------ licht en lucht
sun = meta["sun"]
sdir = b(sun["dir"]).normalized()
world = bpy.data.worlds.new("world")
sc.world = world
world.use_nodes = True
wn = world.node_tree.nodes
wl = world.node_tree.links
bg = wn["Background"]


def nishita(strength=1.0, air=1.0, dust=1.0, ozone=1.0):
    sky = wn.new("ShaderNodeTexSky")
    sky.sky_type = "NISHITA"
    sky.sun_disc = True
    sky.sun_size = math.radians(0.545)
    sky.sun_intensity = 1.0
    sky.sun_elevation = math.asin(max(0.02, sdir.z))
    # Nishita: rotatie 0 = zon richting +Y, 90 graden = -X (nagemeten aan de schaduwen)
    sky.sun_rotation = math.atan2(-sdir.x, sdir.y)
    sky.air_density = air
    sky.dust_density = dust
    sky.ozone_density = ozone
    sky.altitude = 10
    wl.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    return sky


def hedge(hg, count=220000, seed=3):
    """Haag: ~220k blaadjes als particle-instanties op een licht hobbelige doos."""
    import bmesh
    x0, x1 = hg["HX0"], hg["HX1"]
    y0, y1 = -hg["HZ1"], -hg["HZ0"]
    zt = hg["HY"]
    bpy.ops.mesh.primitive_cube_add(size=1)
    em = bpy.context.active_object
    em.name = "haag-drager"
    em.scale = (x1 - x0, y1 - y0, zt)
    em.location = ((x0 + x1) / 2, (y0 + y1) / 2, zt / 2)
    bpy.ops.object.transform_apply(scale=True)
    # bodem weg: daar groeit niets
    bm = bmesh.new(); bm.from_mesh(em.data)
    for f in [f for f in bm.faces if f.normal.z < -0.5]:
        bm.faces.remove(f)
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=24, use_grid_fill=True)
    bm.to_mesh(em.data); bm.free()
    tex = bpy.data.textures.new("haaghobbels", "CLOUDS"); tex.noise_scale = 0.6
    d = em.modifiers.new("hobbels", "DISPLACE"); d.texture = tex; d.strength = 0.22; d.mid_level = 0.5
    # blad
    bm = bmesh.new()
    bmesh.ops.create_circle(bm, cap_ends=True, segments=8, radius=1)
    for v in bm.verts:
        v.co.x *= 0.045; v.co.y *= 0.022; v.co.z = -10 * v.co.x * v.co.x
    leaf_me = bpy.data.meshes.new("blad"); bm.to_mesh(leaf_me); bm.free()
    leaf = bpy.data.objects.new("blad", leaf_me)
    sc.collection.objects.link(leaf)
    leaf.location = (0, 0, -50)  # het origineel zelf ligt uit beeld onder de grond
    mat = bpy.data.materials.new("blad"); mat.use_nodes = True
    nt = mat.node_tree; pb = nt.nodes["Principled BSDF"]
    oi = nt.nodes.new("ShaderNodeObjectInfo")
    cr = nt.nodes.new("ShaderNodeValToRGB")
    els = cr.color_ramp.elements
    els[0].color = (0.05, 0.1, 0.025, 1); els[1].color = (0.17, 0.26, 0.07, 1)
    e = els.new(0.55); e.color = (0.09, 0.16, 0.04, 1)
    e = els.new(0.97); e.color = (0.2, 0.17, 0.06, 1)  # een enkel geelbruin blad
    nt.links.new(oi.outputs["Random"], cr.inputs["Fac"])
    nt.links.new(cr.outputs["Color"], pb.inputs["Base Color"])
    pb.inputs["Roughness"].default_value = 0.4
    pb.inputs["Subsurface Weight"].default_value = 0.0
    pb.inputs["Transmission Weight"].default_value = 0.0
    leaf_me.materials.append(mat)
    ps = em.modifiers.new("blad", "PARTICLE_SYSTEM").particle_system
    st = ps.settings
    st.type = "HAIR"; st.use_advanced_hair = True; st.hair_length = 1.0  # schaalt de instanties mee
    st.count = count; st.emit_from = "FACE"; st.use_even_distribution = True; st.distribution = "RAND"
    st.render_type = "OBJECT"; st.instance_object = leaf
    st.use_rotations = True; st.rotation_mode = "NOR"; st.rotation_factor_random = 0.55
    st.phase_factor_random = 2.0
    st.particle_size = 1.0; st.size_random = 0.5
    em.show_instancer_for_render = False
    ps.seed = seed
    return em


exposure = 0.0
if SCENE == "offerte":
    # kamer: zacht warm omgevingslicht + raam (groot vlaklicht) links-achter + wat zon
    bg.inputs["Color"].default_value = (*kelvin_rgb(4300), 1)
    bg.inputs["Strength"].default_value = 0.12
    win = bpy.data.lights.new("raam", "AREA")
    win.shape = "RECTANGLE"
    win.size, win.size_y = 1.6, 1.2
    win.energy = 260
    win.color = kelvin_rgb(6800)
    wo = bpy.data.objects.new("raam", win)
    sc.collection.objects.link(wo)
    pos = sdir * 1.8
    wo.location = pos
    wo.rotation_euler = (-sdir).to_track_quat("-Z", "Y").to_euler()
    sl = bpy.data.lights.new("zon", "SUN")
    sl.energy = 4.5
    sl.angle = math.radians(1.2)
    sl.color = kelvin_rgb(5600)
    so = bpy.data.objects.new("zon", sl)
    sc.collection.objects.link(so)
    so.rotation_euler = (-sdir).to_track_quat("-Z", "Y").to_euler()
    exposure = -3.0
else:
    nishita(strength=1.0, air=1.0, dust=1.6 if SCENE == "weer" else 2.0, ozone=1.0)
    if SCENE == "weer":
        if meta.get("hedge"):
            hedge(meta["hedge"])
    exposure = -4.2

# ------------------------------------------------------------------ render
r = sc.render
r.engine = "CYCLES"
r.resolution_x, r.resolution_y = W, H
r.resolution_percentage = PCT
r.film_transparent = SCENE == "weer"  # lucht komt uit de achtergrondplaat
cy = sc.cycles
cy.device = "CPU"
cy.samples = SAMPLES
cy.use_adaptive_sampling = True
cy.adaptive_threshold = 0.01
cy.use_denoising = True
cy.denoiser = "OPENIMAGEDENOISE"
cy.max_bounces = 8
cy.diffuse_bounces = 4
cy.glossy_bounces = 4
cy.transmission_bounces = 8
cy.volume_bounces = 1
cy.caustics_reflective = False
cy.caustics_refractive = False
cy.sample_clamp_indirect = 8
cy.volume_step_rate = 8.0 if SCENE == "weer" else 1.0
cy.volume_max_steps = 96
sc.view_settings.view_transform = "Filmic"
sc.view_settings.look = "Medium High Contrast"
sc.view_settings.exposure = exposure
r.image_settings.file_format = "PNG"
r.image_settings.color_depth = "8"
r.image_settings.color_mode = "RGBA" if SCENE == "weer" else "RGB"
tmp = os.path.join(OUT, f".{NAME}-raw.png")
r.filepath = tmp
bpy.ops.render.render(write_still=True)

# ------------------------------------------------------------------ camera-nabewerking
img = bpy.data.images.load(tmp)
img.colorspace_settings.name = "Non-Color"  # waarden zijn al beeldwaarden (AgX); niet nog eens omzetten
w, h = img.size
px4 = np.array(img.pixels[:], dtype=np.float32).reshape(h, w, 4)
px = px4[:, :, :3]
plate_path = os.path.join(EXPORT, NAME + "-plaat.png")
if SCENE == "weer" and os.path.exists(plate_path):
    # stapelwolken uit de achtergrondplaat achter de render leggen (alpha = 0 waar de camera de lucht ziet)
    pl = bpy.data.images.load(plate_path)
    pl.colorspace_settings.name = "Non-Color"
    pw, ph = pl.size
    pa = np.array(pl.pixels[:], dtype=np.float32).reshape(ph, pw, 4)[:, :, :3]
    ys = (np.arange(h) + 0.5) * ph / h - 0.5
    xs = (np.arange(w) + 0.5) * pw / w - 0.5
    X, Y = np.meshgrid(np.clip(xs, 0, pw - 1.001), np.clip(ys, 0, ph - 1.001))
    x0, y0 = X.astype(np.int32), Y.astype(np.int32)
    ax, ay = (X - x0)[:, :, None], (Y - y0)[:, :, None]
    pr = (pa[y0, x0] * (1 - ax) + pa[y0, x0 + 1] * ax) * (1 - ay) + (pa[y0 + 1, x0] * (1 - ax) + pa[y0 + 1, x0 + 1] * ax) * ay
    a = px4[:, :, 3:4]
    px = px * a + pr * (1 - a)
yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
cx, cy_ = (w - 1) / 2, (h - 1) / 2
rr = np.hypot(xx - cx, yy - cy_) / math.hypot(cx, cy_)


def bilinear(ch, x, y):
    x = np.clip(x, 0, w - 1.001); y = np.clip(y, 0, h - 1.001)
    x0 = x.astype(np.int32); y0 = y.astype(np.int32); ax = x - x0; ay = y - y0
    return (ch[y0, x0] * (1 - ax) + ch[y0, x0 + 1] * ax) * (1 - ay) + (ch[y0 + 1, x0] * (1 - ax) + ch[y0 + 1, x0 + 1] * ax) * ay


# kleur en contrast zoals de beeldverwerking van een camera (Filmic is vlak en bleek)
SAT = {"offerte": 1.35, "onderhoud": 1.2, "weer": 1.15}[SCENE]
CON = {"offerte": 0.12, "onderhoud": 0.08, "weer": 0.08}[SCENE]
lum = (0.2126 * px[:, :, 0] + 0.7152 * px[:, :, 1] + 0.0722 * px[:, :, 2])[:, :, None]
px = np.clip(lum + (px - lum) * SAT, 0, 1)
px = px + CON * (px - 0.5) * (1 - np.abs(2 * px - 1)) * 2
ca = 0.0008
out = np.empty_like(px)
out[:, :, 0] = bilinear(px[:, :, 0], cx + (xx - cx) * (1 + ca), cy_ + (yy - cy_) * (1 + ca))
out[:, :, 1] = px[:, :, 1]
out[:, :, 2] = bilinear(px[:, :, 2], cx + (xx - cx) * (1 - ca), cy_ + (yy - cy_) * (1 - ca))
# vignettering (in lineair licht ongeveer: werk met gamma 2.2)
lin = np.power(np.clip(out, 0, 1), 2.2) * (1 - 0.28 * rr ** 2.2)[:, :, None]
out = np.power(lin, 1 / 2.2)
# verscherping (unsharp mask 3x3)
blur = sum(np.roll(np.roll(out, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
out = out + 0.35 * (out - blur)
# sensorruis: luminantie, iets klonterig, sterker in de middentonen
rng = np.random.default_rng(3)
n = rng.normal(0, 1, (h, w)).astype(np.float32)
nb = sum(np.roll(np.roll(n, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1)) / 9
L = out.mean(axis=2)
amp = 0.012 * (0.6 + 1.4 * np.sqrt(np.clip(L, 0, 1)) * (1 - 0.5 * L))
out = out + ((0.5 * n + 1.8 * nb) * amp)[:, :, None]
out = np.clip(out, 0, 1)

print(f"BLENDER raw gemiddelde {px.mean():.3f}, na nabewerking {out.mean():.3f}", flush=True)
final = bpy.data.images.new(NAME, w, h, alpha=False)
final.colorspace_settings.name = "Non-Color"
rgba = np.concatenate([out, np.ones((h, w, 1), np.float32)], axis=2)
final.pixels.foreach_set(rgba.astype(np.float32).ravel())
post = os.path.join(OUT, f".{NAME}-post.png")
final.filepath_raw = post
final.file_format = "PNG"
final.save()

# ------------------------------------------------------------------ webp op drie maten
os.makedirs(OUT, exist_ok=True)
budget = {1600: 240000, 800: 80000, 400: 25000}
for tw in (1600, 800, 400):
    th = round(tw * h / w)
    im = bpy.data.images.load(post, check_existing=False)
    im.colorspace_settings.name = "Non-Color"
    if (tw, th) != (w, h):
        im.scale(tw, th)
    pad = os.path.join(OUT, f"{NAME}-{tw}.webp")
    q = 90
    while True:
        im.file_format = "WEBP"
        im.save(filepath=pad, quality=q)  # save() past geen view transform toe (save_render wel)
        if os.path.getsize(pad) <= budget[tw] or q <= 50:
            break
        q -= 4
    print(f"BLENDER {pad} q={q} {os.path.getsize(pad)} B", flush=True)
    bpy.data.images.remove(im)
os.remove(post)
os.remove(tmp)
print("BLENDER KLAAR", flush=True)
