# Blender Cycles mockup. Chay: blender -b -P build/mock.py -- <A|B> <view> [samples]
# Mo hinh tu theo so do Darling (rong 56, sau 58, cao 184 cm). Decal dan dung PNG artwork that.
import bpy, sys, math, glob, os
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:]
V, VIEW = argv[0], argv[1]
SAMPLES = int(argv[2]) if len(argv) > 2 else 96
RES = (int(argv[3]), int(argv[4])) if len(argv) > 4 else (1500, 2000)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
FOLD = {'A': 'A-The-Helm', 'B': 'B-The-Crew'}[V]


def art(k):
    return glob.glob(f'{ROOT}/{FOLD}/{V}-{k}*.png')[0]


W, D, H = .56, .58, 1.84
HB, BASE, CAST = 1.54, .20, .06   # day hop den, dinh chan tu, cao banh xe
FT, FB, FS = .05, .065, .05       # khung cua
T = .035                          # do day vach

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = SAMPLES
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8
sc.cycles.transparent_max_bounces = 24
sc.render.resolution_x, sc.render.resolution_y = RES
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'None'
sc.world = bpy.data.worlds.new('w')
sc.world.use_nodes = True
sc.world.node_tree.nodes['Background'].inputs[0].default_value = (.82, .80, .76, 1)
sc.world.node_tree.nodes['Background'].inputs[1].default_value = .16


def mat(name, col=(.8, .8, .8), rough=.4, metal=0, emit=None, es=0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1)
        b.inputs['Emission Strength'].default_value = es
    return m


def tex(path, rough=.62, emit=0, alpha=False):
    m = bpy.data.materials.new(os.path.basename(path))
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    t = nt.nodes.new('ShaderNodeTexImage')
    t.image = bpy.data.images.load(path, check_existing=True)
    t.extension = 'CLIP' if alpha else 'EXTEND'
    nt.links.new(t.outputs[0], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough
    b.inputs['Specular IOR Level'].default_value = .07
    if alpha:
        nt.links.new(t.outputs[1], b.inputs['Alpha'])
    if emit:
        nt.links.new(t.outputs[0], b.inputs['Emission Color'])
        b.inputs['Emission Strength'].default_value = emit
    return m


def mesh(name, verts, faces, m, uvs=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    if uvs:
        u = me.uv_layers.new()
        for i, l in enumerate(me.loops):
            u.data[i].uv = uvs[l.vertex_index]
    if smooth:
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    me.materials.append(m)
    return o


def box(name, x0, x1, y0, y1, z0, z1, m, bevel=0):
    v = [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
    o = mesh(name, v, f, m)
    if bevel:
        b = o.modifiers.new('b', 'BEVEL')
        b.width = bevel
        b.segments = 2
    return o


def quad(name, a, b, c, d, m, uv=((0, 0), (1, 0), (1, 1), (0, 1))):
    # a=duoi trai, b=duoi phai, c=tren phai, d=tren trai (nhin tu phia ngoai)
    return mesh(name, [a, b, c, d], [(0, 1, 2, 3)], m, list(uv))


body = mat('body', (.92, .92, .92), .35)
grey = mat('grey', (.07, .075, .08), .4)
mid = mat('mid', (.32, .33, .35), .45)
steel = mat('steel', (.8, .8, .82), .3, 1)
inner = mat('inner', (.9, .91, .92), .35, 0, (1, 1, 1), .12)
led = mat('led', (1, 1, 1), .4, 0, (.96, .98, 1), 7)
rubber = mat('rubber', (.02, .02, .02), .6)
glass = bpy.data.materials.new('glass')
glass.use_nodes = True
nt = glass.node_tree
nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial')
mx = nt.nodes.new('ShaderNodeMixShader')
tr = nt.nodes.new('ShaderNodeBsdfTransparent')
gl = nt.nodes.new('ShaderNodeBsdfGlossy')
fr = nt.nodes.new('ShaderNodeFresnel')
gl.inputs['Roughness'].default_value = .02
fr.inputs['IOR'].default_value = 1.5
nt.links.new(fr.outputs[0], mx.inputs[0])
nt.links.new(tr.outputs[0], mx.inputs[1])
nt.links.new(gl.outputs[0], mx.inputs[2])
nt.links.new(mx.outputs[0], out.inputs[0])

x0, x1 = -W / 2, W / 2
# vo tu
box('L', x0, x0 + T, .05, D, CAST, H, body, .003)
box('R', x1 - T, x1, .05, D, CAST, H, body, .003)
box('Bk', x0, x1, D - T, D, CAST, H, body)
box('Tp', x0, x1, .05, D, HB, H, body)
box('Bt', x0, x1, .05, D, CAST, BASE + .02, grey)
box('Inner-back', x0 + T, x1 - T, D - T - .002, D - T, BASE, HB, inner)
box('Inner-l', x0 + T, x0 + T + .002, .05, D - T, BASE, HB, inner)
box('Inner-r', x1 - T - .002, x1 - T, .05, D - T, BASE, HB, inner)
box('Inner-top', x0 + T, x1 - T, .05, D - T, HB - .002, HB, inner)
box('Inner-bot', x0 + T, x1 - T, .05, D - T, BASE + .02, BASE + .022, inner)
for s, x in ((-1, x0 + T + .012), (1, x1 - T - .012)):
    box('led', x - .004, x + .004, .10, .115, BASE + .05, HB - .03, led)
box('led-top', x0 + .06, x1 - .06, .10, .115, HB - .012, HB - .004, led)

# hong tu: decal phu toan bo mat hong, cat phan banh xe
vb = CAST / H
LS, RS = tex(art('02')), tex(art('03'))
e = .0006
quad('sideL', (x0 - e, D, CAST), (x0 - e, .0, CAST), (x0 - e, .0, H), (x0 - e, D, H), LS,
     ((0, vb), (1, vb), (1, 1), (0, 1)))
quad('sideR', (x1 + e, .0, CAST), (x1 + e, D, CAST), (x1 + e, D, H), (x1 + e, .0, H), RS,
     ((0, vb), (1, vb), (1, 1), (0, 1)))
box('door-edge-l', x0, x0 + FS, -.0, .05, BASE, HB, grey)
box('door-edge-r', x1 - FS, x1, -.0, .05, BASE, HB, grey)

# hop den: mat cong nhe, phat sang tu trong
box('head', x0, x1, -.012, .05, HB, H, mid, .004)
N = 24
hv, hu, hf = [], [], []
bez = .012
yy = lambda t: -.018 - .018 * math.sin(math.pi * t)
for i in range(N + 1):
    t = i / N
    for j, z in enumerate((HB + bez, H - bez)):
        hv.append((x0 + bez + (W - 2 * bez) * t, yy(.5), z) if False else (x0 + bez + (W - 2 * bez) * t, -.014 - .012 * math.sin(math.pi * t), z))
        hu.append((.025 + .95 * t, .03 + .94 * j))
for i in range(N):
    a = i * 2
    hf.append((a, a + 2, a + 3, a + 1))
mesh('head-face', hv, hf, tex(art('01'), .3, .34 if V == 'B' else .9), hu, True)

# khung cua dan decal
FZ0, FZ1 = BASE, HB
y = -.0006
fr_t, fr_b, fr_s = tex(art('04a')), tex(art('04b')), tex(art('04c'))
box('door-t', x0, x1, 0, .05, FZ1 - FT, FZ1, grey)
box('door-b', x0, x1, 0, .05, FZ0, FZ0 + FB, grey)
quad('ft', (x0, y, FZ1 - FT), (x1, y, FZ1 - FT), (x1, y, FZ1), (x0, y, FZ1), fr_t)
quad('fb', (x0, y, FZ0), (x1, y, FZ0), (x1, y, FZ0 + FB), (x0, y, FZ0 + FB), fr_b)
sh = (FZ1 - FT - FZ0 - FB) / 1.3
for nm, a, b in (('fl', x0, x0 + FS), ('fr', x1 - FS, x1)):
    quad(nm, (a, y, FZ0 + FB), (b, y, FZ0 + FB), (b, y, FZ1 - FT), (a, y, FZ1 - FT), fr_s,
         ((0, 1 - sh), (1, 1 - sh), (1, 1), (0, 1)))
# tay nam
box('handle', x0 + .012, x0 + .034, -.03, -.0, .78, 1.02, mid, .004)
# kinh
gz0, gz1 = FZ0 + FB, FZ1 - FT
gx0, gx1 = x0 + FS, x1 - FS
quad('glass', (gx0, .012, gz0), (gx1, .012, gz0), (gx1, .012, gz1), (gx0, .012, gz1), glass)
quad('glassband', (gx0, .0115, gz0), (gx1, .0115, gz0), (gx1, .0115, gz0 + .15), (gx0, .0115, gz0 + .15),
     tex(art('05'), .3, 0, True))

# chan tu: lam gio KHONG dan, chi che bang ten
box('base', x0, x1, .0, .05, CAST, BASE, grey)
for i in range(5):
    z = CAST + .012 + i * .021
    box('slat', x0 + .02, x1 - .02, -.012, .0, z, z + .012, mid, .002)
quad('baseplate', (-.15, -.0006, BASE - .046), (.15, -.0006, BASE - .046), (.15, -.0006, BASE - .006), (-.15, -.0006, BASE - .006), tex(art('06')))
for x in (x0 + .05, x1 - .05):
    for yv in (.06, D - .06):
        bpy.ops.mesh.primitive_cylinder_add(radius=.03, depth=.03, location=(x, yv, .03), rotation=(0, math.pi / 2, 0))
        bpy.context.object.data.materials.append(rubber)

# ke + san pham
levels = [BASE + .025, .50, .76, 1.02, 1.28]
cam_map = {'L': (-2.25, -2.85), 'R': (2.25, -2.85), 'F': (0, -3.7)}
cx, cy = cam_map[VIEW]
prod = sorted(glob.glob(f'{ROOT}/assets/products/*.png'))
cans, bott = prod[:4], prod[4:]
for li, z in enumerate(levels):
    if li:
        box('shelf', gx0 - .01, gx1 + .01, .06, D - T - .02, z - .006, z, steel)
        k = 'beer' if li <= 2 else 'soda'
        quad('strip', (-.22, .058, z - .03), (.22, .058, z - .03), (.22, .058, z + .005), (-.22, .058, z + .005), tex(art(f'07-Nep-ke-{k}'), .4, .25))
    items = cans if li >= 3 else bott
    h = .125 if li >= 3 else .235
    n = 7 if li >= 3 else 7
    for row, yv in enumerate((.26, .14)):
        for i in range(n):
            pth = items[(i + row + li) % 4]
            mtex = tex(pth, .35, 0, True)
            im = bpy.data.images[os.path.basename(pth)]
            w = h * im.size[0] / im.size[1]
            xc = gx0 + .04 + (gx1 - gx0 - .08) * (i + .5 * (row == 0)) / (n - 1 + .001)
            if abs(xc) > (gx1 - .03):
                continue
            yaw = math.atan2(cx - xc, -(cy - yv))
            ca, sa = math.cos(yaw), math.sin(yaw)
            p = lambda dx, zz: (xc + dx * ca, yv + dx * sa, zz)
            quad('p', p(-w / 2, z), p(w / 2, z), p(w / 2, z + h), p(-w / 2, z + h), mtex)

# phong: tuong + san sanh
wall = mat('wall', (.78, .74, .66), .7)
floor = mat('floor', (.20, .17, .15), .16)
quad('floor', (-8, -8, 0), (8, -8, 0), (8, 8, 0), (-8, 8, 0), floor)
quad('wall', (-8, D + .25, 0), (8, D + .25, 0), (8, D + .25, 5), (-8, D + .25, 5), wall)


def area(loc, size, e, col=(1, .96, .9)):
    l = bpy.data.lights.new('a', 'AREA')
    l.size, l.energy, l.color = size, e, col
    o = bpy.data.objects.new('a', l)
    o.location = loc
    sc.collection.objects.link(o)
    o.rotation_euler = (Vector((0, .2, 1.1)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


area((-2.8, -1.6, 2.7), 3, 95)
area((2.8, -1.6, 2.7), 3, 95)
area((0, -3, 3.0), 2.5, 45)

cam = bpy.data.cameras.new('c')
cam.lens = 60
co = bpy.data.objects.new('c', cam)
sc.collection.objects.link(co)
co.location = (cx, cy, 1.05)
cam.shift_y = -.012
co.rotation_euler = (Vector((0, .2, 1.05)) - co.location).to_track_quat('-Z', 'Y').to_euler()
sc.camera = co

prefs = bpy.context.preferences.addons['cycles'].preferences
for dev in ('OPTIX', 'CUDA', 'HIP', 'ONEAPI'):
    try:
        prefs.compute_device_type = dev
        prefs.get_devices()
        if any(d.type == dev for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == dev
            sc.cycles.device = 'GPU'
            print('GPU', dev)
            break
    except Exception:
        pass
sc.render.filepath = f'{ROOT}/Mockups/{V}-mock-{VIEW}.png'
bpy.ops.render.render(write_still=True)
