"""The Signal, 3D test. Everything is built by code in Blender (no downloaded assets).
usage: python3 scene.py <first_frame> <last_frame> <out_dir> [resolution_percent] [samples]
Vertical 1080 x 1920, 24 frames per second, 10 seconds = frames 0..239."""
import bpy, bmesh, sys, os, math, random
import numpy as np
from mathutils import Vector, Matrix, Euler

FPS = 24
R = math.radians
argv = sys.argv[1:]
F0, F1 = int(argv[0]), int(argv[1]); OUT = argv[2]
PCT = int(argv[3]) if len(argv) > 3 else 100
SAMPLES = int(argv[4]) if len(argv) > 4 else 96

bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = SAMPLES
S.cycles.use_denoising = True; S.cycles.use_adaptive_sampling = True; S.cycles.adaptive_threshold = 0.02
S.cycles.max_bounces = 6; S.cycles.diffuse_bounces = 3; S.cycles.glossy_bounces = 3; S.cycles.caustics_reflective = False; S.cycles.caustics_refractive = False
S.cycles.sample_clamp_indirect = 6
S.render.resolution_x = 1080; S.render.resolution_y = 1920; S.render.resolution_percentage = PCT
S.render.image_settings.file_format = 'PNG'; S.render.fps = FPS
try:
    S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e:
    print('look not set', e)
S.view_settings.exposure = -0.15
COL = S.collection

# ---------- helpers ----------
def mat(name, color, rough=0.5, sss=0.0, emit=None, estr=0.0, metal=0.0, coat=0.0, sheen=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    if sss:
        b.inputs['Subsurface Weight'].default_value = sss; b.inputs['Subsurface Radius'].default_value = (0.9, 0.35, 0.2); b.inputs['Subsurface Scale'].default_value = 0.03
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.05
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    return m

def bsdf(m): return m.node_tree.nodes['Principled BSDF']

def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); COL.objects.link(e); e.location = loc
    if parent: e.parent = parent
    return e

def finish(o, m=None, parent=None, smooth=True):
    if m: o.data.materials.append(m)
    if parent: o.parent = parent
    if smooth:
        for p in o.data.polygons: p.use_smooth = True
    return o

def sphere(name, r, loc, m, parent=None, scale=(1, 1, 1), seg=48, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=seg, ring_count=seg // 2, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    return finish(o, m, parent)

def cyl(name, r, depth, loc, m, parent=None, rot=(0, 0, 0), verts=48, bevel=0.0):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts)
    o = bpy.context.object; o.name = name
    if bevel:
        md = o.modifiers.new('bev', 'BEVEL'); md.width = bevel; md.segments = 4; md.limit_method = 'ANGLE'
    return finish(o, m, parent)

def box(name, size, loc, m, parent=None, bevel=0.01, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        md = o.modifiers.new('bev', 'BEVEL'); md.width = bevel; md.segments = 3
    return finish(o, m, parent, smooth=bool(bevel))

def torus(name, R1, r2, loc, m, parent=None, rot=(0, 0, 0), keep=None, scale=(1, 1, 1)):
    bpy.ops.mesh.primitive_torus_add(major_radius=R1, minor_radius=r2, location=loc, rotation=rot, major_segments=64, minor_segments=16)
    o = bpy.context.object; o.name = name; o.scale = scale
    if keep:
        bm = bmesh.new(); bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co)], context='VERTS'); bm.to_mesh(o.data); bm.free()
    return finish(o, m, parent)

def half_dome(name, r, m, parent, loc=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=r, location=loc, segments=48, ring_count=24)
    o = bpy.context.object; o.name = name
    bm = bmesh.new(); bm.from_mesh(o.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < -1e-5], context='VERTS'); bm.to_mesh(o.data); bm.free()
    return finish(o, m, parent)

def tube(name, n, radius, m):
    c = bpy.data.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = radius; c.bevel_resolution = 8; c.use_fill_caps = True; c.resolution_u = 16
    sp = c.splines.new('BEZIER'); sp.bezier_points.add(n - 1)
    for p in sp.bezier_points: p.handle_left_type = 'AUTO'; p.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, c); COL.objects.link(o); c.materials.append(m)
    return o

def set_tube(o, pts):
    for p, v in zip(o.data.splines[0].bezier_points, pts): p.co = v
    for p in o.data.splines[0].bezier_points: p.handle_left_type = 'AUTO'; p.handle_right_type = 'AUTO'

def light_area(name, loc, target, power, color, size=1.0, size_y=None):
    l = bpy.data.lights.new(name, 'AREA'); l.energy = power; l.color = color; l.size = size
    if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
    o = bpy.data.objects.new(name, l); COL.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o

def sm(a, b, t):
    if b == a: return 1.0 if t >= b else 0.0
    x = min(1, max(0, (t - a) / (b - a))); return x * x * (3 - 2 * x)

def over(a, b, t, k=1.6):  # ease out with a small overshoot
    x = min(1, max(0, (t - a) / (b - a))); x -= 1; return 1 + (k + 1) * x ** 3 + k * x ** 2

def mix(a, b, k): return a + (b - a) * k

# ---------- materials ----------
SKIN = mat('skin', (0.50, 0.28, 0.18), 0.48, sss=0.35)
SKIN_D = mat('skin_d', (0.44, 0.23, 0.15), 0.5, sss=0.3)
HAIR = mat('hair', (0.012, 0.008, 0.007), 0.62)
WHITE = mat('eye', (0.93, 0.93, 0.92), 0.12, coat=1.0)
IRIS = mat('iris', (0.16, 0.07, 0.025), 0.2, coat=1.0)
PUPIL = mat('pupil', (0.004, 0.004, 0.004), 0.1, coat=1.0)
GLINT = mat('glint', (1, 1, 1), 0.2, emit=(1, 1, 1), estr=6)
HOOD = mat('hood', (0.13, 0.03, 0.30), 0.9, sheen=0.25)
HOOD_D = mat('hood_d', (0.08, 0.02, 0.19), 0.9, sheen=0.25)
RED = mat('red', (0.75, 0.03, 0.03), 0.28, coat=0.6)
DARK = mat('dark', (0.02, 0.022, 0.028), 0.45)
RUBBER = mat('rubber', (0.012, 0.012, 0.014), 0.75)
MOUTH = mat('mouth', (0.10, 0.012, 0.02), 0.5)
LIP = mat('lip', (0.38, 0.13, 0.11), 0.4, sss=0.2)
DESK = mat('desk', (0.045, 0.05, 0.06), 0.32, metal=0.2)
WALL = mat('wall', (0.035, 0.05, 0.065), 0.8)
METAL = mat('metal', (0.10, 0.11, 0.13), 0.35, metal=0.9)
MUG = mat('mug', (0.85, 0.42, 0.08), 0.25, coat=0.5)
KEY = mat('key', (0.03, 0.03, 0.035), 0.5)

# ---------- room ----------
box('floor', (8, 8, 0.1), (0, 0, -0.05), WALL, bevel=0)
box('wall', (8, 0.1, 5), (0, 2.25, 2.0), WALL, bevel=0)
box('wallL', (0.1, 8, 5), (-2.6, 0, 2.0), WALL, bevel=0)
box('wallR', (0.1, 8, 5), (2.6, 0, 2.0), WALL, bevel=0)
# big wall screen
SCR_Z = 2.02; SCR_W = 1.55; SCR_H = 0.84
box('frame', (SCR_W + 0.1, 0.08, SCR_H + 0.1), (0, 2.16, SCR_Z), DARK, bevel=0.015)
W_, H_ = 620, 336
img = np.zeros((H_, W_, 4), np.float32); img[..., 3] = 1
img[..., 0] = 0.004; img[..., 1] = 0.02; img[..., 2] = 0.045
for x in range(0, W_, 31): img[:, x:x + 1, :3] += (0.0, 0.05, 0.07)
for y in range(0, H_, 28): img[y:y + 1, :, :3] += (0.0, 0.05, 0.07)
im = bpy.data.images.new('grid', W_, H_, float_buffer=True); im.pixels = img.ravel().tolist()
SCREEN = bpy.data.materials.new('screen'); SCREEN.use_nodes = True
nt = SCREEN.node_tree; b = nt.nodes['Principled BSDF']; tex = nt.nodes.new('ShaderNodeTexImage'); tex.image = im
b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = 0.2
nt.links.new(tex.outputs['Color'], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 3.0
bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 2.115, SCR_Z), rotation=(R(90), 0, 0))
scr = bpy.context.object; scr.scale = (SCR_W, SCR_H, 1); scr.data.materials.append(SCREEN)
# the signal line (a glowing tube that i reshape on every frame)
SIG = mat('sig', (0, 0, 0), 0.3, emit=(0.15, 1.0, 0.35), estr=14)
NP = 220
sc = bpy.data.curves.new('signal', 'CURVE'); sc.dimensions = '3D'; sc.bevel_depth = 0.0075; sc.bevel_resolution = 3
ssp = sc.splines.new('POLY'); ssp.points.add(NP - 1); sig = bpy.data.objects.new('signal', sc); COL.objects.link(sig); sc.materials.append(SIG)
ALERT = mat('alert', (0, 0, 0), 0.3, emit=(1.0, 0.08, 0.05), estr=0)
sphere('alertdot', 0.028, (SCR_W / 2 - 0.09, 2.10, SCR_Z + SCR_H / 2 - 0.08), ALERT, seg=24)
# equipment racks under the screen, with small lights
random.seed(4)
LEDS = []
for k, (c, e) in enumerate([((0.1, 1, 0.3), 9), ((1, 0.55, 0.05), 9), ((1, 0.08, 0.05), 8), ((0.2, 0.6, 1), 9), ((0.1, 1, 0.3), 9), ((0.2, 0.6, 1), 8)]):
    LEDS.append((mat('led%d' % k, (0, 0, 0), 0.3, emit=c, estr=e), e, random.uniform(0.6, 2.4), random.uniform(0, 6)))
for sx in (-1, 1):
    box('rack', (0.9, 0.5, 1.5), (sx * 0.98, 1.95, 0.75), DARK, bevel=0.02)
    for row in range(9):
        box('slot', (0.8, 0.02, 0.012), (sx * 0.98, 1.695, 0.25 + row * 0.14), METAL, bevel=0)
        for i in range(7):
            if random.random() < 0.72:
                sphere('led', 0.011, (sx * 0.98 - 0.33 + i * 0.11 + random.uniform(-0.01, 0.01), 1.69, 0.31 + row * 0.14), random.choice(LEDS)[0], seg=12)
# desk and props
box('desk', (2.6, 0.85, 0.06), (0, -0.62, 0.74), DESK, bevel=0.012)
box('deskfront', (2.6, 0.04, 0.72), (0, -1.02, 0.37), DESK, bevel=0.005)
box('kbd', (0.42, 0.14, 0.018), (0.0, -0.66, 0.781), KEY, bevel=0.006, rot=(R(-3), 0, 0))
for r in range(4):
    for c in range(12):
        box('k', (0.027, 0.024, 0.008), (-0.185 + c * 0.0335, -0.705 + r * 0.03, 0.795 + r * 0.0016), DARK, bevel=0.003)
cyl('mug', 0.045, 0.1, (-0.27, -0.78, 0.82), MUG, bevel=0.008)
torus('mughandle', 0.03, 0.009, (-0.325, -0.78, 0.82), MUG, rot=(R(90), 0, 0))
cyl('coffee', 0.039, 0.004, (-0.27, -0.78, 0.867), mat('coffee', (0.03, 0.012, 0.004), 0.15))
# back of her monitor, low in the foreground
box('monitor', (0.5, 0.035, 0.3), (0.43, -0.95, 0.9), RUBBER, bevel=0.012, rot=(R(-8), 0, R(-14)))
cyl('monstand', 0.02, 0.2, (0.43, -0.95, 0.8), METAL)

# ---------- Maya ----------
root = empty('maya', (0, 0.06, 0))
torso = empty('torso', (0, 0, 0.47), root)          # pivot at the hips, leans forward
sphere('body', 1, (0, 0, 0.27), HOOD, torso, scale=(0.30, 0.205, 0.36))
sphere('shoulderL', 0.115, (-0.245, 0, 0.455), HOOD, torso); sphere('shoulderR', 0.115, (0.245, 0, 0.455), HOOD, torso)
torus('hoodroll', 0.15, 0.062, (0, 0.045, 0.565), HOOD_D, torso, rot=(R(-18), 0, 0), scale=(1.05, 1, 0.8))
cyl('pocket', 0.012, 0.3, (0, -0.2, 0.12), HOOD_D, torso, rot=(0, R(90), 0))
cyl('string1', 0.007, 0.2, (-0.05, -0.2, 0.42), mat('str', (0.8, 0.78, 0.7), 0.7), torso, rot=(R(8), 0, 0))
cyl('string2', 0.007, 0.16, (0.05, -0.2, 0.44), bpy.data.materials['str'], torso, rot=(R(8), 0, 0))
cyl('neck', 0.062, 0.2, (0, 0.005, 0.60), SKIN_D, torso)
head = empty('head', (0, 0, 0.66), torso)            # pivot at the base of the skull
HC = Vector((0, 0, 0.215))                           # centre of the head ball
sphere('skull', 0.24, HC, SKIN, head, scale=(1, 0.96, 1.0), seg=64)
sphere('nose', 0.03, HC + Vector((0, -0.232, -0.045)), SKIN_D, head, scale=(1, 1, 0.85), seg=24)
EYES = []
for sx in (-1, 1):
    ec = HC + Vector((sx * 0.098, -0.158, 0.02))
    sphere('eyeball', 0.07, ec, WHITE, head)
    look = empty('look', ec, head)
    sphere('iris', 0.037, (0, -0.0655, 0), IRIS, look, scale=(1, 0.15, 1), seg=32)
    sphere('pupil', 0.019, (0, -0.0688, 0), PUPIL, look, scale=(1, 0.15, 1), seg=24)
    sphere('glint', 0.0085, (0.014, -0.0705, 0.016), GLINT, look, scale=(1, 0.3, 1), seg=16)
    sphere('glint2', 0.004, (-0.013, -0.0705, -0.012), GLINT, look, scale=(1, 0.3, 1), seg=12)
    lid = empty('lid', ec, head)
    half_dome('lidskin', 0.0765, SKIN_D, lid)
    torus('lash', 0.0765, 0.0038, (0, 0, 0), HAIR, lid, keep=lambda co: co.y < 0.02)
    low = empty('lowlid', ec, head)
    d = half_dome('lowskin', 0.0755, SKIN, low); d.rotation_euler = (R(180), 0, 0)
    brow = sphere('brow', 1, HC + Vector((sx * 0.098, -0.213, 0.118)), HAIR, head, scale=(0.058, 0.014, 0.0125), seg=24)
    EYES.append(dict(look=look, lid=lid, low=low, brow=brow, sx=sx, browz=brow.location.z))
mouth = sphere('mouth', 1, HC + Vector((0, -0.2, -0.118)), MOUTH, head, scale=(0.045, 0.03, 0.006), seg=32)
lipU = sphere('lipU', 1, HC + Vector((0, -0.207, -0.108)), LIP, head, scale=(0.05, 0.018, 0.009), seg=24)
lipD = sphere('lipD', 1, HC + Vector((0, -0.203, -0.13)), LIP, head, scale=(0.042, 0.018, 0.01), seg=24)
# hair: a cap, a mass of small curls, a bun on top
def hairline(co): return co.z * 1.0 + co.y * 0.85 > 0.085
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.25, location=HC, segments=64, ring_count=32)
cap = bpy.context.object
bm = bmesh.new(); bm.from_mesh(cap.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not hairline(v.co)], context='VERTS'); bm.to_mesh(cap.data); bm.free(); finish(cap, HAIR, head)
bm = bmesh.new(); random.seed(11); n = 0
while n < 420:
    v = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
    if not hairline(v * 0.25 + Vector((0, 0, -0.012))): continue
    r = random.uniform(0.026, 0.046)
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r, matrix=Matrix.Translation(HC + v * random.uniform(0.243, 0.262))); n += 1
BUN = HC + Vector((0, 0.075, 0.275))
bmesh.ops.create_icosphere(bm, subdivisions=3, radius=0.105, matrix=Matrix.Translation(BUN))
for i in range(110):
    v = Vector((random.gauss(0, 1), random.gauss(0, 1), random.gauss(0, 1))).normalized()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=random.uniform(0.024, 0.04), matrix=Matrix.Translation(BUN + v * random.uniform(0.095, 0.115)))
for sx in (-1, 1):                                   # two loose curls by the face
    for i in range(5):
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=0.022 - i * 0.002, matrix=Matrix.Translation(HC + Vector((sx * (0.2 + 0.006 * i), -0.135 + 0.004 * i, 0.07 - i * 0.034))))
me = bpy.data.meshes.new('curls'); bm.to_mesh(me); bm.free()
curls = bpy.data.objects.new('curls', me); COL.objects.link(curls); finish(curls, HAIR, head)
# red headphones
torus('band', 0.262, 0.019, HC, RED, head, rot=(R(90), 0, 0), keep=lambda co: co.y > 0.03, scale=(1, 1, 1))
PHONES = []
for sx in (-1, 1):
    cup = empty('cup', HC + Vector((sx * 0.243, 0.0, -0.01)), head)
    cyl('cupshell', 0.085, 0.06, (sx * 0.022, 0, 0), RED, cup, rot=(0, R(90), 0), bevel=0.016)
    cyl('cushion', 0.08, 0.03, (-sx * 0.012, 0, 0), RUBBER, cup, rot=(0, R(90), 0), bevel=0.012)
    cyl('cupdisc', 0.045, 0.012, (sx * 0.05, 0, 0), METAL, cup, rot=(0, R(90), 0), bevel=0.004)
    PHONES.append(cup)
# arms: soft tubes that i reshape every frame, hands with a thumb
armL = tube('armL', 3, 0.062, HOOD); armR = tube('armR', 3, 0.062, HOOD)
def hand(name):
    h = empty(name)
    sphere(name + 'palm', 1, (0, 0, 0), SKIN, h, scale=(0.055, 0.07, 0.034), seg=32)
    for i in range(4): sphere(name + 'f%d' % i, 1, (-0.036 + i * 0.024, -0.075, 0), SKIN, h, scale=(0.0125, 0.042, 0.0125), seg=16)
    sphere(name + 'thumb', 1, (0.058, -0.02, 0), SKIN, h, scale=(0.014, 0.036, 0.014), seg=16, rot=(0, 0, R(-40)))
    cyl(name + 'cuff', 0.068, 0.04, (0, 0.075, 0), HOOD_D, h, rot=(R(90), 0, 0), bevel=0.012)
    return h
handL = hand('handL'); handR = hand('handR'); handR.scale = (-1, 1, 1)

# ---------- lights and camera ----------
world = bpy.data.worlds.new('w'); S.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.007, 0.014, 1)
L_screen = light_area('L_screen', (0, 2.0, SCR_Z), (0, 0, 1.2), 250, (0.25, 0.6, 1.0), 1.5, 0.8)       # the wall screen: rim light on hair and shoulders
L_mon = light_area('L_mon', (0.3, -0.88, 0.95), (0, 0.0, 1.3), 30, (0.35, 0.7, 1.0), 0.5, 0.3)        # her own monitor: light on the face
L_warm = light_area('L_warm', (-1.5, -0.7, 1.9), (0, 0, 1.25), 150, (1.0, 0.55, 0.22), 0.7)           # warm desk lamp from the side
L_kick = light_area('L_kick', (1.7, 1.2, 1.9), (0, 0.1, 1.3), 90, (0.3, 0.45, 1.0), 0.6)              # cool edge light
cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d); COL.objects.link(cam); S.camera = cam
cam_d.lens = 58; cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 2.6; cam_d.clip_start = 0.05

# ---------- the performance ----------
T_SIG = 3.0

def pose(t):
    alert = sm(T_SIG + 0.25, T_SIG + 0.6, t)              # 0 = sleepy, 1 = wide awake
    wake = over(T_SIG + 0.28, T_SIG + 0.85, t)            # same thing with a little bounce
    nod = sm(1.0, 2.5, t) * (1 - sm(T_SIG + 0.2, T_SIG + 0.45, t))   # she is falling asleep
    lean = sm(5.0, 6.3, t)                                # leans toward her monitor
    turn = sm(6.6, 7.4, t) * (1 - sm(8.2, 8.9, t))        # glance back at the wall screen
    gasp = sm(8.7, 9.1, t)
    breath = math.sin(t * 2 * math.pi / (3.6 - 1.6 * alert))
    # body
    torso.rotation_euler = (R(mix(-7, 0, min(1, wake)) - 9 * lean - 1.2 * breath * (1 - 0.5 * alert)), R(mix(-3, 0, alert)), R(-10 * turn))
    torso.scale = (1 + 0.012 * breath, 1 + 0.02 * breath, 1)
    # head: tilted on her hand, sinking, then snapping up
    hx = mix(-10 - 9 * nod, 4, min(1.08, wake)) - 5 * lean + 9 * turn - 4 * gasp
    hy = mix(-15 - 3 * nod, 0, min(1.05, wake))
    hz = -32 * turn + 2.0 * math.sin(t * 0.9) * (1 - alert)
    head.rotation_euler = (R(hx), R(hy), R(hz))
    head.location = (0, 0, 0.66)
    # eyes
    blink = 0.0
    for b0 in (0.55, T_SIG + 1.35, T_SIG + 1.62, 6.25, 8.35):
        blink = max(blink, sm(b0, b0 + 0.07, t) * (1 - sm(b0 + 0.09, b0 + 0.2, t)))
    twitch = sm(T_SIG + 0.05, T_SIG + 0.12, t) * (1 - sm(T_SIG + 0.14, T_SIG + 0.24, t))
    lid_sleepy = mix(-22, 30, nod) - 14 * twitch
    lid_open = -70 + 14 * lean * (1 - turn) - 10 * gasp       # narrow when she concentrates, wide when she gasps
    lid = mix(lid_sleepy, lid_open, min(1.0, wake * 1.0))
    lid = mix(lid, 34, blink)
    look_x = mix(18, 12, alert) + 3 * lean - 24 * turn - 6 * gasp
    look_z = -30 * turn + 2.5 * math.sin(t * 7.3) * alert * (1 - turn) * (1 - gasp)     # eyes run along the line she reads
    for e in EYES:
        e['lid'].rotation_euler = (R(lid), 0, 0)
        e['low'].rotation_euler = (R(mix(72, 78, alert) - 9 * lean * (1 - turn)), 0, 0)
        e['look'].rotation_euler = (R(look_x), 0, R(look_z))
        up = mix(-0.012 - 0.006 * nod, 0.03, min(1.1, wake)) - 0.022 * lean * (1 - turn) + 0.02 * gasp
        e['brow'].location.z = e['browz'] + up
        e['brow'].rotation_euler = (0, R(e['sx'] * (mix(8, -10, alert) + 16 * lean * (1 - turn) - 10 * gasp)), 0)
    # mouth
    op = 0.006 + 0.012 * sm(T_SIG + 0.4, T_SIG + 0.7, t) * (1 - sm(4.6, 5.2, t)) + 0.03 * gasp
    wd = mix(0.045, 0.036, alert) - 0.012 * gasp
    mouth.scale = (wd, 0.03, op); lipU.scale = (wd + 0.006, 0.018, 0.009); lipD.scale = (wd, 0.018, 0.01)
    lipU.location.z = HC.z - 0.108 + op * 0.55; lipD.location.z = HC.z - 0.13 - op * 0.75
    bpy.context.view_layer.update()
    # arms and hands (world positions, solved after the body moved)
    TM = torso.matrix_world; HM = head.matrix_world
    shL = TM @ Vector((-0.25, -0.02, 0.44)); shR = TM @ Vector((0.25, -0.02, 0.44))
    # her right hand (our left) holds her cheek, then drops flat on the desk
    cheek = HM @ (HC + Vector((-0.215, -0.1, -0.1)))
    deskL = Vector((-0.2, -0.5, 0.815))
    k = sm(T_SIG + 0.55, T_SIG + 1.25, t)
    hl = cheek.lerp(deskL, k) + Vector((0, 0, 0.12 * math.sin(math.pi * k)))
    elL = Vector((-0.44, -0.33, 0.83)).lerp(Vector((-0.5, -0.2, 0.86)), k)
    set_tube(armL, [shL, elL, hl + (elL - hl).normalized() * 0.06])
    handL.location = hl
    a = (hl - elL).normalized()
    handL.rotation_euler = (-a).to_track_quat('Y', 'Z').to_euler() if k < 0.5 else Euler((0, 0, R(mix(-25, 12, k))))
    if k < 0.5: handL.rotation_euler.rotate_axis('Y', R(70))
    # her left hand rests on the desk, then presses the headphone
    deskR = Vector((0.2, -0.5, 0.815)); cupw = PHONES[1].matrix_world @ Vector((0.085, -0.02, 0.0))
    k2 = sm(5.1, 6.0, t) * (1 - sm(8.3, 9.0, t))
    hr = deskR.lerp(cupw, k2) + Vector((0.1 * math.sin(math.pi * k2), -0.06 * math.sin(math.pi * k2), 0))
    elR = Vector((0.5, -0.22, 0.86)).lerp(Vector((0.56, -0.12, 0.98)), k2)
    set_tube(armR, [shR, elR, hr + (elR - hr).normalized() * 0.06])
    handR.location = hr
    handR.rotation_euler = Euler((R(80 * k2), R(-70 * k2), R(mix(-12, 0, k2))))
    # the signal on the wall screen
    xs = np.linspace(-SCR_W / 2 + 0.05, SCR_W / 2 - 0.05, NP); rng = np.random.default_rng(int(t * FPS) + 7)
    ph = xs * 3.2 - t * 2.4
    noise = 0.012 * np.sin(ph * 9.0) + 0.008 * rng.standard_normal(NP)
    on = sm(T_SIG, T_SIG + 0.15, t)
    u = (xs * 1.9 - t * 1.25) % 1.0
    pulse = sum(np.exp(-((u - c) / 0.013) ** 2) * h for c, h in ((0.2, 0.30), (0.28, 0.2), (0.36, 0.30), (0.62, 0.12)))
    lead = np.clip((xs - (SCR_W / 2 - (t - T_SIG) * 2.4)) * 30, 0, 1) if t >= T_SIG else 0     # the pulses enter from the right
    zs = noise + pulse * on * lead
    for p, x, z in zip(ssp.points, xs, zs): p.co = (x, 2.095, SCR_Z + z, 1)
    beat = 0.5 + 0.5 * math.sin((t - T_SIG) * 2 * math.pi * 1.25)
    g = on * (0.65 + 0.35 * beat)
    bsdf(SIG).inputs['Emission Strength'].default_value = 8 + 14 * g
    bsdf(ALERT).inputs['Emission Strength'].default_value = 18 * on * (1 if (t * 2.5) % 1 < 0.55 else 0.08)
    # lights follow the story: cool and sleepy, then green and pulsing
    L_screen.data.color = (mix(0.25, 0.10, on), mix(0.6, 1.0, on), mix(1.0, 0.35, on)); L_screen.data.energy = 230 + 170 * g
    L_mon.data.color = (mix(0.35, 0.55, on), mix(0.7, 1.0, on), mix(1.0, 0.62, on)); L_mon.data.energy = 22 + 8 * g + 6 * lean
    L_warm.data.energy = 170 + 30 * on
    for m_, e0, sp_, ph_ in LEDS:
        bsdf(m_).inputs['Emission Strength'].default_value = e0 * (0.25 + 0.75 * (math.sin(t * sp_ * (1 + 2 * on) + ph_) > -0.2))
    # camera: slow push in, a small jolt when the signal lands, then close on her eyes
    push = sm(0.0, 10.0, t); close = sm(8.4, 10.0, t)
    jolt = math.exp(-max(0, t - T_SIG - 0.3) * 5) * math.sin((t - T_SIG - 0.3) * 30) * 0.006 if t > T_SIG + 0.3 else 0
    cx = mix(0.10, 0.03, push) + 0.02 * math.sin(t * 0.5)
    cam.location = (cx, mix(-3.05, -2.3, push) + 0.55 * close, mix(1.34, 1.3, push) + jolt)
    eye = HM @ (HC + Vector((0, -0.2, 0.02)))
    tgt = Vector((0.0, 0.0, mix(1.37, 1.33, push))).lerp(eye, 0.35 + 0.5 * close)
    cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
    cam_d.dof.focus_distance = (eye - cam.location).length
    cam_d.lens = mix(58, 66, close)

os.makedirs(OUT, exist_ok=True)
for f in range(F0, F1 + 1):
    pose(f / FPS)
    S.render.filepath = os.path.join(OUT, 'f%04d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('FRAME DONE', f, flush=True)
