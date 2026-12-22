"""Blender shelf mockup for the shelf wobblers (mini-mart shelf, wobbler clipped in the price channel).

Run:  python mockup_prep.py && python make_shelf_wobblers.py
      blender -b -P mockup_shelf.py -- <out_dir> [preview]
"""
import json
import math
import subprocess
import sys
from pathlib import Path

import bpy

sys.path.insert(0, str(Path(__file__).resolve().parent))
import mockup_3d as m3  # noqa: E402  (shared studio, lights, photo cards)

M = m3.M
GAP = 130.0  # product pitch on the shelf (mm)
CARD = (106.0, 156.0)  # wobbler texture = die 100 x 150 + 3 mm bleed
SHOTS = {"shelf-hard-soda": ["can"], "shelf-craft-beer": ["bottle"], "shelf-full": ["can", "bottle"]}
TIER = 420.0  # shelf spacing for the two-tier shot


def box(name, x, y, z, mat):
    """Axis box from (min, max) tuples in mm."""
    bpy.ops.mesh.primitive_cube_add(size=1)
    ob = bpy.context.active_object
    ob.name = name
    ob.location = [(a + b) / 2 * M for a, b in (x, y, z)]
    ob.scale = [(b - a) * M for a, b in (x, y, z)]
    ob.data.materials.append(mat)


def wobbler_mat(key):
    m = bpy.data.materials.new(f"{key}-wobbler")
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage")
    t.image = m3.img(m3.ASSETS / f"{key}-wobbler-3d.png")
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[7].default_value = (0.92, 0.92, 0.9, 1)  # unprinted back
    nt.links.new(geo.outputs["Backfacing"], mix.inputs["Factor"])
    nt.links.new(t.outputs["Color"], mix.inputs[6])
    nt.links.new(mix.outputs[2], p.inputs["Base Color"])
    nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
    p.inputs["Roughness"].default_value = 0.4
    p.inputs["Coat Weight"].default_value = 0.3
    m.surface_render_method = "DITHERED"
    return m


def add_wobbler(key, x0, z_shelf, tilt_deg, yaw_deg):
    """Card hinged at the top of the price channel, leaning out a little, slight twist."""
    w, h = CARD
    t, yaw = math.radians(tilt_deg), math.radians(yaw_deg)
    top, y0 = z_shelf - 2 + 3, -13.0  # die top 5 mm under the shelf top (3 mm bleed above)

    def P(u, v):  # u: mm from left, v: mm down from top
        dx = u - w / 2
        return (x0 + dx * math.cos(yaw), y0 - dx * math.sin(yaw) - v * math.sin(t), top - v * math.cos(t))

    m3.quad(f"{key}-wobbler", [P(0, 0), P(0, h), P(w, h), P(w, 0)], [(0, 1), (0, 0), (1, 0), (1, 1)],
            wobbler_mat(key))


def shelf(z, length, mats):
    box("board", (-length / 2, length / 2), (-6, 330), (z - 22, z), mats["board"])
    box("channel", (-length / 2, length / 2), (-11, -6), (z - 44, z + 1), mats["channel"])


def build(name, data):
    m3.reset()
    bpy.data.objects.remove(bpy.data.objects["floor"])
    mats = {"board": m3.flat_mat("board", (0.2, 0.2, 0.2), 0.5),
            "channel": m3.flat_mat("channel", (0.33, 0.33, 0.32), 0.3)}
    kinds = SHOTS[name]
    length = GAP * 4 + 120
    jit = [(-3, 2), (4, -3), (-2, -2), (3, 3)]  # tilt/yaw variation so the row doesn't look copy-pasted
    for tier, kind in enumerate(kinds):
        z = -tier * TIER
        shelf(z, length, mats)
        row = [d for d in data if d["kind"] == kind]
        for i, d in enumerate(row):
            x = (i - 1.5) * GAP
            d = dict(d)
            m3_add_photo(d, x, z)
            add_wobbler(d["key"], x, z, 7 + jit[i][0], jit[i][1])
    top = max(d["h"] for d in data if d["kind"] == kinds[0])
    bottom = -(len(kinds) - 1) * TIER - 160
    cz = (top + bottom) / 2
    span_v = top - bottom + 60
    portrait = len(kinds) > 1
    m3.studio(0, cz, span_v if portrait else max(span_v * 1.62, length - 60), portrait)
    scale = min((span_v / 300) ** 2, 2.4)  # lights tuned for a ~300 mm frame; cap or the 2-tier shot blows out
    for ld in bpy.data.lights:
        ld.energy *= scale
    m3.render(m3.OUT / f"3D-{name}.jpg")


def m3_add_photo(d, x, z):
    """Product photo card standing on the shelf, 70 mm back from the edge."""
    w, h, y = d["w"], d["h"], 70.0
    m3.quad(f"{d['key']}-photo", [(x - w / 2, y, z + h), (x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + h)],
            [(0, 1), (0, 0), (1, 0), (1, 1)], m3.photo_mat(d["key"]))
    # contact shadow: the photo card is flat, so fake the round footprint
    sw, sd = w * 0.75, w * 0.45
    m3.quad(f"{d['key']}-shadow", [(x - sw, y + sd, z + 0.3), (x - sw, y - sd, z + 0.3), (x + sw, y - sd, z + 0.3),
                                   (x + sw, y + sd, z + 0.3)], [(0, 1), (0, 0), (1, 0), (1, 1)], shadow_mat())


def shadow_mat():
    if "contact" in bpy.data.materials:
        return bpy.data.materials["contact"]
    m = bpy.data.materials.new("contact")
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.remove(nt.nodes["Principled BSDF"])
    uv = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Location"].default_value = (-1, -1, 0)
    mp.inputs["Scale"].default_value = (2, 2, 1)
    gr = nt.nodes.new("ShaderNodeTexGradient")
    gr.gradient_type = "SPHERICAL"
    ramp = nt.nodes.new("ShaderNodeMath")
    ramp.operation, ramp.inputs[1].default_value = "POWER", 1.6
    k = nt.nodes.new("ShaderNodeMath")
    k.operation, k.inputs[1].default_value = "MULTIPLY", 0.75
    tr, em = nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeEmission")
    em.inputs["Color"].default_value = (0, 0, 0, 1)
    mx = nt.nodes.new("ShaderNodeMixShader")
    L = nt.links.new
    L(uv.outputs["UV"], mp.inputs["Vector"])
    L(mp.outputs["Vector"], gr.inputs["Vector"])
    L(gr.outputs["Fac"], ramp.inputs[0])
    L(ramp.outputs[0], k.inputs[0])
    L(k.outputs[0], mx.inputs["Fac"])
    L(tr.outputs[0], mx.inputs[1])
    L(em.outputs[0], mx.inputs[2])
    L(mx.outputs[0], nt.nodes["Material Output"].inputs["Surface"])
    m.surface_render_method = "BLENDED"
    return m


def main():
    m3.OUT.mkdir(parents=True, exist_ok=True)
    data = json.loads((m3.ASSETS / "scene.json").read_text())
    only = [a[5:] for a in m3.ARGS if a.startswith("shot=")]
    if only:
        build(only[0], data)
        return
    names = ["shelf-hard-soda"] if m3.PREVIEW else list(SHOTS)
    for n in names:  # one process per shot (see mockup_3d.py)
        subprocess.run([bpy.app.binary_path, "-b", "--factory-startup", "-P", __file__, "--", str(m3.OUT),
                        f"shot={n}"] + (["preview"] if m3.PREVIEW else []), check=True)


if __name__ == "__main__":
    main()
