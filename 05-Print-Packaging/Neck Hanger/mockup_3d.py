"""Blender 3D mockups of the neck hangers on the real product photos.

Run:  python mockup_prep.py
      blender -b -P mockup_3d.py -- <out_dir> [preview]
Products are the brand-kit photos on vertical cards (2.5D); the hangers are real 3D geometry:
can collar = flat ring on the shoulder + tag folded down in front; bottle hanger = card through the neck.
"""
import json
import math
import sys
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(bpy.path.abspath("//")) if bpy.data.filepath else Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "mockup_assets"
ARGS = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
OUT = Path(ARGS[0]) if ARGS else ROOT / "mockup_renders"
PREVIEW = "preview" in ARGS
M = 0.001  # mm -> m

DIE = {"can": dict(H=180.0, fold=80.0, ring_c=40.0), "bottle": dict(H=150.0, hole_y=22.0)}
CAN_TILT = math.radians(4)  # folded tag leans out a little
BOTTLE_TILT = math.radians(18)  # card rests on the neck, bottom swings out over the shoulder
CAN_PHOTO_Y = -20 * M  # photo card sits near the can's front skin so shadows land close


# ---------- helpers ----------
def quad(name, verts, uvs, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([Vector(v) * M for v in verts], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new()
    for i, loop in enumerate(me.loops):
        uv.data[i].uv = uvs[loop.vertex_index]
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def img(path):
    return bpy.data.images.load(str(path), check_existing=True)


def photo_mat(key):
    m = bpy.data.materials.new(f"{key}-photo")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = img(ASSETS / f"{key}-photo.png")
    nt.links.new(t.outputs["Color"], p.inputs["Base Color"])
    nt.links.new(t.outputs["Color"], p.inputs["Emission Color"])
    nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Emission Strength"].default_value = 0.3  # keep the photo's own lighting readable
    p.inputs["Roughness"].default_value = 0.85
    p.inputs["Specular IOR Level"].default_value = 0.15
    m.surface_render_method = "DITHERED"
    return m


def tag_mat(key):
    m = bpy.data.materials.new(f"{key}-tag")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    f, b = (nt.nodes.new("ShaderNodeTexImage") for _ in range(2))
    f.image, b.image = img(ASSETS / f"{key}-tag-front.png"), img(ASSETS / f"{key}-tag-back.png")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(geo.outputs["Backfacing"], mix.inputs["Factor"])
    nt.links.new(f.outputs["Color"], mix.inputs[6])
    nt.links.new(b.outputs["Color"], mix.inputs[7])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    nt.links.new(f.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.42  # coated card stock
    p.inputs["Coat Weight"].default_value = 0.25
    m.surface_render_method = "DITHERED"
    return m


def flat_mat(name, rgb, rough=0.6):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*rgb, 1)
    p.inputs["Roughness"].default_value = rough
    return m


# ---------- product + hanger ----------
def add_product(d, x0):
    key, kind, w, h = d["key"], d["kind"], d["w"], d["h"]
    py = CAN_PHOTO_Y / M if kind == "can" else 0.0
    quad(f"{key}-photo", [(x0 - w / 2, py, h), (x0 - w / 2, py, 0), (x0 + w / 2, py, 0), (x0 + w / 2, py, h)],
         [(0, 1), (0, 0), (1, 0), (1, 1)], photo_mat(key))
    tm = tag_mat(key)
    zr = h - d["rest_from_top"]
    if kind == "can":
        g = DIE["can"]
        vf = 1 - g["fold"] / g["H"]
        far, near = g["ring_c"], g["fold"] - g["ring_c"]  # ring centred on the can axis
        # ring: printed side up, die top = far side
        quad(f"{key}-collar", [(x0 - 40, far, zr), (x0 - 40, -near, zr), (x0 + 40, -near, zr), (x0 + 40, far, zr)],
             [(0, 1), (0, vf), (1, vf), (1, 1)], tm)
        L = g["H"] - g["fold"]
        yb, zb = -near - L * math.sin(CAN_TILT), zr - L * math.cos(CAN_TILT)
        quad(f"{key}-tag", [(x0 - 40, -near, zr), (x0 - 40, yb, zb), (x0 + 40, yb, zb), (x0 + 40, -near, zr)],
             [(0, vf), (0, 0), (1, 0), (1, vf)], tm)
    else:
        g = DIE["bottle"]
        s, c = math.sin(BOTTLE_TILT), math.cos(BOTTLE_TILT)

        def P(dy):  # point on the card's centre line, dy = die y in mm
            t = dy - g["hole_y"]
            return -t * s, zr - t * c

        (yt, zt), (yb, zb) = P(0), P(g["H"])
        quad(f"{key}-tag", [(x0 - 40, yt, zt), (x0 - 40, yb, zb), (x0 + 40, yb, zb), (x0 + 40, yt, zt)],
             [(0, 1), (0, 0), (1, 0), (1, 1)], tm)


# ---------- studio ----------
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    try:
        sc.render.engine = "BLENDER_EEVEE"
    except TypeError:
        sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.view_settings.view_transform = "Standard"
    sc.view_settings.look = "None"
    if hasattr(sc.eevee, "use_raytracing"):
        sc.eevee.use_raytracing = True
    sc.eevee.taa_render_samples = 16 if PREVIEW else 96
    world = bpy.data.worlds.new("w")
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.02, 0.022, 1)
    world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
    sc.world = world
    # floor + back wall: charcoal like the reference
    floor = flat_mat("floor", (0.045, 0.045, 0.05), 0.35)
    wall = flat_mat("wall", (0.045, 0.045, 0.05), 0.6)  # same as floor: no hard horizon
    quad("floor", [(-2000, 2000, 0), (-2000, -2000, 0), (2000, -2000, 0), (2000, 2000, 0)],
         [(0, 1), (0, 0), (1, 0), (1, 1)], floor)
    quad("wall", [(-2000, 260, 2000), (-2000, 260, 0), (2000, 260, 0), (2000, 260, 2000)],
         [(0, 1), (0, 0), (1, 0), (1, 1)], wall)


def light(name, loc, target, power, size, color=(1, 1, 1)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy, ld.size, ld.color = power, size, color
    ob = bpy.data.objects.new(name, ld)
    ob.location = Vector(loc) * M
    bpy.context.scene.collection.objects.link(ob)
    ob.rotation_euler = (Vector(target) * M - ob.location).to_track_quat("-Z", "Y").to_euler()


def studio(cx, cz, span_mm, portrait):
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = (1600, 2000) if portrait else (2600, 1600)
    if PREVIEW:
        sc.render.resolution_percentage = 35
    t = (cx, 0, cz)
    light("key", (cx - 450, -650, cz + 650), t, 9, 0.9)
    light("fill", (cx + 600, -500, cz + 150), t, 3, 1.2, (0.95, 0.97, 1))
    light("rim", (cx + 200, 400, cz + 600), t, 6, 0.5, (1, 0.93, 0.85))
    cam_d = bpy.data.cameras.new("cam")
    cam_d.lens = 70
    cam_d.sensor_fit = "VERTICAL" if portrait else "HORIZONTAL"
    fov_half = math.atan((24 if portrait else 36) / 2 / 70)
    dist = span_mm / 2 / math.tan(fov_half)
    el = math.radians(9)
    cam = bpy.data.objects.new("cam", cam_d)
    cam.location = Vector((cx, -dist * math.cos(el), cz + dist * math.sin(el))) * M
    cam.rotation_euler = (Vector(t) * M - cam.location).to_track_quat("-Z", "Y").to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam


def render(path):
    bpy.context.scene.render.filepath = str(path)
    bpy.context.scene.render.image_settings.file_format = "JPEG"
    bpy.context.scene.render.image_settings.quality = 92
    bpy.ops.render.render(write_still=True)
    print("rendered", path)


LINEUPS = {"lineup-hard-soda": ("can", 105), "lineup-craft-beer": ("bottle", 98)}


def shot(name, data):
    reset()
    if name in LINEUPS:  # shelf line-up
        kind, gap = LINEUPS[name]
        row = [d for d in data if d["kind"] == kind]
        for i, d in enumerate(row):
            add_product(d, (i - (len(row) - 1) / 2) * gap)
        h = max(d["h"] for d in row)
        studio(0, h * 0.5, gap * len(row) + 40, False)
    else:  # one hero per product
        d = next(d for d in data if d["key"] == name)
        add_product(d, 0)
        studio(0, d["h"] * 0.52, d["h"] * 1.32, True)
    render(OUT / f"3D-{name}.jpg")


def main():
    import subprocess
    OUT.mkdir(parents=True, exist_ok=True)
    data = json.loads((ASSETS / "scene.json").read_text())
    only = [a[5:] for a in ARGS if a.startswith("shot=")]
    if only:
        shot(only[0], data)
        return
    # ponytail: one Blender process per shot - EEVEE drops lights after a factory reset in the same process
    names = [d["key"] for d in data] + list(LINEUPS)
    if PREVIEW:
        names = ["flying-bees", "lineup-hard-soda"]
    for n in names:
        subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "-P", __file__, "--", str(OUT), f"shot={n}"]
                       + (["preview"] if PREVIEW else []), check=True)


if __name__ == "__main__":
    main()
