"""3:07, part 1. Everything is built by code in Blender (no downloaded assets).
usage: python3 scene307.py <first_frame> <last_frame> <out_dir> [resolution_percent] [samples] [timing.json]
Vertical 1080 x 1920, 24 frames per second. Times come from timing.json (made with the voices)."""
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
S.cycles.max_bounces = 5; S.cycles.diffuse_bounces = 3; S.cycles.glossy_bounces = 3; S.cycles.caustics_reflective = False; S.cycles.caustics_refractive = False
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


import json
TIMING = json.load(open(argv[5] if len(argv) > 5 else os.path.join(os.path.dirname(os.path.abspath(__file__)), 'ep1', 'timing.json')))
EV = TIMING['events']; LN = {l['id']: l for l in TIMING['lines']}; MOUTH = TIMING['mouth']; DUR = TIMING['dur']
S.view_settings.exposure = 0.0

def text(body, size, loc, m, parent=None, align='CENTER', rot=(0, 0, 0), extrude=0.0):
    c = bpy.data.curves.new('t', 'FONT'); c.body = body; c.size = size; c.align_x = align; c.align_y = 'CENTER'; c.extrude = extrude
    o = bpy.data.objects.new('t_' + body[:8], c); COL.objects.link(o); o.location = loc; o.rotation_euler = rot; c.materials.append(m)
    if parent: o.parent = parent
    return o

def shaped_ball(name, scale, loc, m, parent, shape, seg=72):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=loc, segments=seg, ring_count=seg // 2)
    o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        x, y, z = shape(*v.co); v.co = (x * scale[0], y * scale[1], z * scale[2])
    return finish(o, m, parent)

def emit(name, color, strength):
    return mat(name, (0, 0, 0), 0.4, emit=color, estr=strength)

# ---------- materials ----------
SKIN = mat('skin', (0.74, 0.43, 0.29), 0.45, sss=0.4)
SKIN_D = mat('skin_d', (0.66, 0.36, 0.25), 0.5, sss=0.35)
WHITE = mat('eye', (0.92, 0.92, 0.9), 0.1, coat=1.0)
IRIS = mat('iris', (0.10, 0.045, 0.02), 0.2, coat=1.0)
PUPIL = mat('pupil', (0.003, 0.003, 0.003), 0.1, coat=1.0)
GLINT = emit('glint', (1, 1, 1), 3.5)
LIP = mat('lip', (0.62, 0.27, 0.24), 0.4, sss=0.3)
MOUTH_M = mat('mouth', (0.07, 0.01, 0.015), 0.5)
TEETH = mat('teeth', (0.85, 0.83, 0.78), 0.3)
PJ = mat('pj', (0.62, 0.22, 0.17), 0.9, sheen=0.3)
PJ_D = mat('pj_d', (0.42, 0.13, 0.10), 0.9, sheen=0.3)
HAIR = bpy.data.materials.new('hair'); HAIR.use_nodes = True
_n = HAIR.node_tree; _b = _n.nodes['Principled BSDF']; _b.inputs['Base Color'].default_value = (0.06, 0.028, 0.016, 1); _b.inputs['Roughness'].default_value = 0.42
_tc = _n.nodes.new('ShaderNodeTexCoord'); _mp = _n.nodes.new('ShaderNodeMapping'); _mp.inputs['Scale'].default_value = (38, 38, 2.5)
_wv = _n.nodes.new('ShaderNodeTexNoise'); _wv.inputs['Scale'].default_value = 6.0; _wv.inputs['Detail'].default_value = 3.0
_bp = _n.nodes.new('ShaderNodeBump'); _bp.inputs['Strength'].default_value = 0.55; _bp.inputs['Distance'].default_value = 0.01
_n.links.new(_tc.outputs['Object'], _mp.inputs['Vector']); _n.links.new(_mp.outputs['Vector'], _wv.inputs['Vector']); _n.links.new(_wv.outputs['Fac'], _bp.inputs['Height']); _n.links.new(_bp.outputs['Normal'], _b.inputs['Normal'])
WALL = mat('wall', (0.30, 0.28, 0.31), 0.9)
CEIL = mat('ceil', (0.42, 0.41, 0.42), 0.9)
FLOOR = mat('floor', (0.10, 0.065, 0.045), 0.45)
WOOD = mat('wood', (0.16, 0.085, 0.045), 0.4)
SHEET = mat('sheet', (0.62, 0.62, 0.64), 0.85, sheen=0.3)
BLANKET = mat('blanket', (0.16, 0.25, 0.30), 0.95, sheen=0.5)
DARK = mat('dark', (0.015, 0.016, 0.02), 0.35)
GLASS = mat('glassy', (0.01, 0.01, 0.012), 0.08, coat=1.0)
CURTAIN = mat('curtain', (0.38, 0.33, 0.30), 0.95, sheen=0.4)
POT = mat('pot', (0.55, 0.50, 0.44), 0.6)
LEAF = mat('leaf', (0.03, 0.14, 0.05), 0.5)
METAL = mat('metal', (0.3, 0.3, 0.32), 0.3, metal=0.9)

# ---------- the bedroom ----------
box('floor', (5, 6, 0.1), (0, -0.5, -0.05), FLOOR, bevel=0)
box('ceiling', (5, 6, 0.1), (0, -0.5, 2.55), CEIL, bevel=0)
box('wallL', (0.1, 6, 2.6), (-1.95, -0.5, 1.25), WALL, bevel=0); box('wallR', (0.1, 6, 2.6), (1.95, -0.5, 1.25), WALL, bevel=0); box('wallF', (5, 0.1, 2.6), (0, -3.4, 1.25), WALL, bevel=0)
WX0, WX1, WZ0, WZ1 = -1.5, -0.7, 0.95, 1.95       # the window, in the wall behind the bed
box('wb1', (1.95 + WX0, 0.1, 2.6), ((-1.95 + WX0) / 2, 1.65, 1.25), WALL, bevel=0)
box('wb2', (1.95 - WX1, 0.1, 2.6), ((1.95 + WX1) / 2, 1.65, 1.25), WALL, bevel=0)
box('wb3', (WX1 - WX0, 0.1, WZ0), ((WX0 + WX1) / 2, 1.65, WZ0 / 2), WALL, bevel=0)
box('wb4', (WX1 - WX0, 0.1, 2.5 - WZ1), ((WX0 + WX1) / 2, 1.65, (2.5 + WZ1) / 2), WALL, bevel=0)
WHITEP = mat('paint', (0.6, 0.6, 0.6), 0.5)
for x in (WX0, WX1, (WX0 + WX1) / 2): box('wf', (0.04, 0.06, WZ1 - WZ0), (x, 1.63, (WZ0 + WZ1) / 2), WHITEP, bevel=0.004)
for z in (WZ0, WZ1, (WZ0 + WZ1) / 2): box('wf', (WX1 - WX0 + 0.04, 0.06, 0.04), ((WX0 + WX1) / 2, 1.63, z), WHITEP, bevel=0.004)
box('sill', (WX1 - WX0 + 0.16, 0.14, 0.03), ((WX0 + WX1) / 2, 1.56, WZ0 - 0.015), WHITEP, bevel=0.006)
for sx, x in ((-1, WX0 - 0.12), (1, WX1 + 0.1)):      # curtains: a row of soft folds
    for i in range(5): cyl('fold', 0.035, 1.35, (x + sx * 0.0 + (i - 2) * 0.045, 1.55, 1.45), CURTAIN, verts=16)
cyl('rod', 0.012, 1.5, ((WX0 + WX1) / 2, 1.55, 2.14), METAL, rot=(0, R(90), 0))
# night outside: a dark sky and a few far windows
box('sky', (14, 0.1, 9), (0, 9, 2), emit('sky', (0.02, 0.035, 0.09), 1.0), bevel=0)
random.seed(8)
for i in range(26):
    box('farwin', (0.1, 0.02, 0.14), (random.uniform(-4.5, 1.5), 8.9, random.uniform(0.6, 3.4)), emit('fw%d' % (i % 3), [(1, 0.7, 0.35), (0.9, 0.85, 0.7), (0.5, 0.7, 1)][i % 3], random.uniform(2, 6)), bevel=0)
# bed
box('bedbase', (1.5, 2.15, 0.3), (0, 0.5, 0.17), WOOD, bevel=0.02)
box('mattress', (1.42, 2.05, 0.2), (0, 0.5, 0.42), SHEET, bevel=0.05)
box('headboard', (1.56, 0.08, 0.75), (0, 1.56, 0.72), WOOD, bevel=0.03)
box('pillow', (0.62, 0.36, 0.14), (0.0, 1.31, 0.6), SHEET, bevel=0.06, rot=(R(-12), 0, 0))
box('pillow2', (0.5, 0.34, 0.13), (0.42, 1.34, 0.58), SHEET, bevel=0.06, rot=(R(-8), 0, R(14)))
bl = box('blanket', (1.5, 1.5, 0.12), (0, 0.02, 0.56), BLANKET, bevel=0.05)
sphere('legs', 1, (0.02, 0.2, 0.56), BLANKET, scale=(0.3, 0.72, 0.16))
sphere('knees', 1, (0.05, 0.12, 0.6), BLANKET, scale=(0.24, 0.2, 0.17))
sphere('fold1', 1, (0, 0.72, 0.6), BLANKET, scale=(0.72, 0.09, 0.075)); sphere('fold2', 1, (-0.25, 0.4, 0.6), BLANKET, scale=(0.3, 0.07, 0.05), rot=(0, 0, R(25)))
# nightstand with the clock
box('nstand', (0.5, 0.45, 0.55), (1.02, 1.3, 0.275), WOOD, bevel=0.015)
box('drawer', (0.42, 0.02, 0.16), (1.02, 1.07, 0.4), mat('wood2', (0.2, 0.11, 0.06), 0.4), bevel=0.006); sphere('knob', 0.015, (1.02, 1.055, 0.4), METAL, seg=16)
CLOCK = empty('clock', (1.06, 1.26, 0.62)); CLOCK.rotation_euler = (0, 0, R(40))
box('clockbody', (0.2, 0.07, 0.1), (0, 0, 0), DARK, CLOCK, bevel=0.014)
DIG = emit('digits', (1.0, 0.16, 0.05), 7.0)
clock_txt = text('3:06', 0.062, (0, -0.037, 0), DIG, CLOCK, rot=(R(90), 0, 0))
cyl('lampbase', 0.06, 0.02, (1.14, 1.42, 0.56), METAL); cyl('lamppole', 0.008, 0.25, (1.14, 1.42, 0.69), METAL)
bpy.ops.mesh.primitive_cone_add(radius1=0.1, radius2=0.06, depth=0.14, location=(1.14, 1.42, 0.86)); finish(bpy.context.object, mat('shade', (0.5, 0.45, 0.38), 0.8))
# framed photo of Nora and Adam: the film opens on it
FRAME = empty('frame', (0.87, 1.4, 0.628)); FRAME.rotation_euler = (R(-8), 0, R(8))
box('fr_wood', (0.125, 0.012, 0.155), (0, 0, 0), mat('fr_wood', (0.07, 0.04, 0.025), 0.35), FRAME, bevel=0.004)
box('fr_photo', (0.105, 0.004, 0.135), (0, -0.006, 0), mat('fr_bg', (0.55, 0.42, 0.26), 0.6), FRAME, bevel=0)
box('fr_sea', (0.105, 0.0042, 0.045), (0, -0.0062, -0.045), mat('fr_sea', (0.12, 0.3, 0.42), 0.6), FRAME, bevel=0)
FY = -0.009
sphere('fn_hair', 0.021, (-0.022, FY, 0.004), HAIR, FRAME, scale=(1, 0.05, 1.3), seg=24)
sphere('fn_face', 0.0155, (-0.022, FY - 0.001, 0.006), SKIN, FRAME, scale=(1, 0.05, 1.08), seg=24)
sphere('fn_body', 0.022, (-0.023, FY - 0.0005, -0.043), PJ, FRAME, scale=(1, 0.05, 1.0), seg=24)
sphere('fa_body', 0.026, (0.022, FY - 0.0005, -0.04), mat('fa_shirt', (0.08, 0.16, 0.3), 0.8), FRAME, scale=(1, 0.05, 1.05), seg=24)
sphere('fa_hair', 0.0185, (0.022, FY - 0.0008, 0.03), DARK, FRAME, scale=(1, 0.05, 0.95), seg=24)
sphere('fa_face', 0.017, (0.022, FY - 0.0014, 0.022), SKIN_D, FRAME, scale=(1, 0.05, 1.08), seg=24)
sphere('fa_beard', 0.0125, (0.022, FY - 0.0018, 0.008), mat('beard', (0.05, 0.03, 0.02), 0.8), FRAME, scale=(1.1, 0.05, 0.42), seg=24)
for sx_ in (-1, 1):
    sphere('fn_eye', 0.002, (-0.022 + sx_ * 0.0055, FY - 0.0022, 0.008), DARK, FRAME, scale=(1, 0.3, 1), seg=10)
    sphere('fa_eye', 0.0021, (0.022 + sx_ * 0.006, FY - 0.0026, 0.026), DARK, FRAME, scale=(1, 0.3, 1), seg=10)
sphere('fn_smile', 0.004, (-0.022, FY - 0.0022, -0.001), LIP, FRAME, scale=(1.3, 0.3, 0.35), seg=12)
# the phone lying on the nightstand (first shot only)
PH_TABLE = empty('ph_table', (0.9, 1.13, 0.556)); PH_TABLE.rotation_euler = (0, 0, R(28))
box('pt_body', (0.075, 0.155, 0.009), (0, 0, 0), DARK, PH_TABLE, bevel=0.003)
SCR_T = emit('scr_t', (0.55, 0.7, 1.0), 0.0)
box('pt_screen', (0.068, 0.146, 0.001), (0, 0, 0.005), SCR_T, PH_TABLE, bevel=0)
# decor: picture, small warm lights over the headboard, a plant
box('frame', (0.5, 0.03, 0.65), (0.45, 1.585, 1.72), DARK, bevel=0.006)
box('art', (0.44, 0.01, 0.59), (0.45, 1.566, 1.72), mat('art', (0.55, 0.42, 0.3), 0.7), bevel=0)
sphere('artsun', 0.11, (0.5, 1.566, 1.8), mat('art2', (0.75, 0.3, 0.12), 0.7), scale=(1, 0.04, 1)); box('arthill', (0.44, 0.012, 0.2), (0.45, 1.563, 1.53), mat('art3', (0.12, 0.2, 0.25), 0.7), bevel=0)
FAIRY = emit('fairy', (1.0, 0.62, 0.25), 5.0)
for i in range(13):
    u = i / 12; sphere('fl', 0.012, (-0.62 + 1.75 * u, 1.585, 1.24 + 0.12 * math.sin(u * math.pi * 3) ** 2 - 0.1 * math.sin(u * math.pi)), FAIRY, seg=10)
cyl('pot', 0.13, 0.26, (-1.5, -0.2, 0.13), POT, bevel=0.02)
random.seed(3)
for i in range(11):
    a = i * 2.4; l = random.uniform(0.3, 0.55)
    sphere('leaf', 1, (-1.5 + math.cos(a) * 0.12, -0.2 + math.sin(a) * 0.12, 0.3 + l * 0.75), LEAF, scale=(0.05, 0.016, l), rot=(R(random.uniform(10, 30)) * math.sin(a), R(random.uniform(10, 30)) * math.cos(a), a), seg=16)
box('rug', (1.2, 0.9, 0.012), (0.2, -1.2, 0.006), mat('rug', (0.35, 0.2, 0.16), 0.95), bevel=0.004)

# ---------- Nora ----------
root = empty('nora', (0, 0.78, 0))
torso = empty('torso', (0, 0, 0.56), root)
def torso_shape(x, y, z):
    # shoulders wide, flatter top, a waist, so the body reads as a person and not a ball
    w = 1.0 - 0.22 * max(0, -z) + 0.10 * max(0, z - 0.2)
    top = z if z < 0.55 else 0.55 + (z - 0.55) * 0.55
    return x * w, y * (1 - 0.12 * max(0, -z)), top
shaped_ball('body', (0.158, 0.096, 0.265), (0, 0, 0.2), PJ, torso, torso_shape, seg=48)
sphere('shL', 0.054, (-0.145, 0, 0.368), PJ, torso); sphere('shR', 0.054, (0.145, 0, 0.368), PJ, torso)
torus('collar', 0.06, 0.02, (0, -0.008, 0.418), PJ_D, torso, rot=(R(-12), 0, 0))
cyl('neck', 0.044, 0.14, (0, 0.006, 0.46), SKIN_D, torso)
head = empty('head', (0, 0.005, 0.508), torso)
HC = Vector((0, -0.012, 0.185))
def head_shape(x, y, z):
    if z < 0:
        k = (-z) ** 1.5; x *= 1 - 0.33 * k; y *= 1 - (0.20 if y < 0 else 0.42) * k
    y *= 0.94 if y < 0 else 0.97
    return x, y, z
HS = (0.182, 0.188, 0.2)
skull = shaped_ball('skull', HS, HC, SKIN, head, head_shape)
bpy.context.view_layer.update()
def surf(x, z):          # where the face surface is, for a point seen from the front (head-centre coordinates)
    ok, loc, nrm, idx = skull.ray_cast(Vector((x, -1, z)), Vector((0, 1, 0)))
    return loc.y if ok else -HS[1]
def F(x, z, push=0.0): return HC + Vector((x, surf(x, z) + push, z))
for sx in (-1, 1): sphere('ear', 1, HC + Vector((sx * 0.158, 0.02, -0.015)), SKIN_D, head, scale=(0.014, 0.03, 0.043), seg=20)
shaped_ball('nose', (0.017, 0.02, 0.016), F(0, -0.045, -0.004), SKIN, head, lambda x, y, z: (x, y, z), seg=28)
EYES = []; ER = 0.043
for sx in (-1, 1):
    ex, ez = sx * 0.07, 0.012
    ec = HC + Vector((ex, surf(ex, ez) + ER * 0.72, ez))
    sphere('eyeball', ER, ec, WHITE, head)
    look = empty('look', ec, head)
    sphere('iris', 0.026, (0, -ER * 0.935, 0), IRIS, look, scale=(1, 0.15, 1), seg=32)
    pupil = sphere('pupil', 0.013, (0, -ER * 0.982, 0), PUPIL, look, scale=(1, 0.15, 1), seg=24)
    sphere('glint', 0.0056, (0.01, -ER * 1.005, 0.011), GLINT, look, scale=(1, 0.3, 1), seg=14)
    lid = empty('lid', ec, head); half_dome('lidskin', ER * 1.09, SKIN_D, lid)
    torus('lash', ER * 1.09, 0.0026, (0, 0, 0), HAIR, lid, keep=lambda co: co.y < 0.012)
    low = empty('lowlid', ec, head); d = half_dome('lowskin', ER * 1.075, SKIN, low); d.rotation_euler = (R(180), 0, 0)
    bz = 0.078
    brow = sphere('brow', 1, F(ex * 1.02, bz, -0.004), HAIR, head, scale=(0.036, 0.008, 0.006), seg=20)
    EYES.append(dict(look=look, lid=lid, low=low, brow=brow, pupil=pupil, sx=sx, browz=brow.location.z))
MZ = -0.1
mouth = sphere('mouth', 1, F(0, MZ, 0.006), MOUTH_M, head, scale=(0.026, 0.02, 0.003), seg=28)
teeth = box('teeth', (0.03, 0.008, 0.005), F(0, MZ + 0.004, 0.005), TEETH, head, bevel=0.002)
lipU = sphere('lipU', 1, F(0, MZ + 0.0045, 0.002), LIP, head, scale=(0.028, 0.012, 0.0042), seg=24)
lipD = sphere('lipD', 1, F(0, MZ - 0.0055, 0.002), LIP, head, scale=(0.024, 0.012, 0.005), seg=24)
LIPU_Z, LIPD_Z = lipU.location.z, lipD.location.z
# hair: a shell that follows the head, a back mass to the shoulders, a swept fringe, loose locks
def hairline(co): return co.z + 0.75 * co.y > -0.022
bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=HC, segments=72, ring_count=36)
cap = bpy.context.object
for v in cap.data.vertices:
    x, y, z = head_shape(*v.co); v.co = (x * HS[0] * 1.075, y * HS[1] * 1.07, z * HS[2] * 1.07)
bm = bmesh.new(); bm.from_mesh(cap.data)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if not hairline(v.co)], context='VERTS'); bm.to_mesh(cap.data); bm.free(); finish(cap, HAIR, head)
sphere('hairback', 1, HC + Vector((0, 0.085, -0.13)), HAIR, head, scale=(0.165, 0.09, 0.2))
sphere('hairtop', 1, HC + Vector((0, 0.02, 0.115)), HAIR, head, scale=(0.165, 0.175, 0.105))
for sx in (-1, 1):
    sphere('lock', 1, HC + Vector((sx * 0.158, -0.035, -0.13)), HAIR, head, scale=(0.034, 0.05, 0.17), rot=(R(6), R(sx * 5), 0))
    sphere('lock2', 1, HC + Vector((sx * 0.135, 0.05, -0.2)), HAIR, head, scale=(0.06, 0.06, 0.15))
for i, (x, tilt, ln) in enumerate([(-0.115, -40, 0.05), (-0.065, -32, 0.05), (-0.012, -26, 0.046), (0.045, -18, 0.042), (0.1, 16, 0.046), (0.14, 32, 0.05)]):
    z = 0.142 - abs(x) * 0.2
    sphere('fringe%d' % i, 1, HC + Vector((x, surf(x, z) - 0.012, z)), HAIR, head, scale=(0.034, 0.02, ln), rot=(R(-14), R(tilt), 0), seg=24)
# arms, hands, phone
armL = tube('armL', 3, 0.037, PJ); armR = tube('armR', 3, 0.037, PJ)
def hand(name):
    h = empty(name)
    sphere(name + 'palm', 1, (0, 0, 0), SKIN, h, scale=(0.04, 0.05, 0.022), seg=28)
    for i in range(4): sphere(name + 'f%d' % i, 1, (-0.027 + i * 0.018, -0.058, 0), SKIN, h, scale=(0.0095, 0.034, 0.0095), seg=14)
    sphere(name + 'thumb', 1, (0.043, -0.015, 0), SKIN, h, scale=(0.0105, 0.03, 0.0105), seg=14, rot=(0, 0, R(-40)))
    cyl(name + 'cuff', 0.054, 0.035, (0, 0.06, 0), PJ_D, h, rot=(R(90), 0, 0), bevel=0.01)
    return h
handL = hand('handL'); handR = hand('handR'); handR.scale = (-1, 1, 1)
PHONE = empty('phone')
box('ph_body', (0.075, 0.009, 0.155), (0, 0, 0), DARK, PHONE, bevel=0.003)
SCR_H = emit('scr_h', (0.6, 0.75, 1.0), 3.0)
box('ph_screen', (0.068, 0.001, 0.146), (0, 0.005, 0), SCR_H, PHONE, bevel=0)
sphere('ph_cam', 0.008, (-0.022, -0.005, 0.058), GLASS, PHONE, scale=(1, 0.3, 1), seg=16)

# ---------- a second phone, far from the room, for the two screen close-ups ----------
RIG = empty('rig', (30, 0, 0))
box('rig_bed', (1.2, 1.2, 0.05), (0, 0, -0.04), BLANKET, RIG, bevel=0.01)
sphere('rig_fold', 1, (0.05, 0.1, -0.02), BLANKET, RIG, scale=(0.5, 0.05, 0.02), rot=(0, 0, R(30)))
RP = empty('rig_phone', (0, 0, 0.02), RIG)
box('rp_body', (0.078, 0.16, 0.009), (0, 0, 0), DARK, RP, bevel=0.004)
box('rp_screen', (0.07, 0.15, 0.0008), (0, 0, 0.0047), emit('rp_bg', (0.012, 0.016, 0.03), 1.0), RP, bevel=0)
sphere('rig_thumb', 1, (0.036, -0.062, 0.016), SKIN, RP, scale=(0.011, 0.04, 0.011), rot=(0, 0, R(28)), seg=20)
sphere('rig_palm', 1, (0.06, -0.07, -0.01), SKIN, RP, scale=(0.03, 0.07, 0.03), seg=20)
for i in range(3): sphere('rig_f%d' % i, 1, (-0.04, -0.02 + i * 0.03, 0.0), SKIN, RP, scale=(0.012, 0.012, 0.01), seg=14)
UIW = emit('ui_w', (1, 1, 1), 2.6); UIG = emit('ui_g', (0.55, 0.6, 0.7), 1.3); UIGR = emit('ui_gr', (0.2, 1.0, 0.5), 3.0); UIV = emit('ui_v', (0.45, 0.3, 1.0), 2.2); UIC = emit('ui_c', (0.16, 0.18, 0.24), 1.0)
ZUI = 0.0054
ui1 = empty('ui1', (0, 0, 0), RP); ui2 = empty('ui2', (0, 0, 0), RP)
text('3:07', 0.0062, (-0.026, 0.0685, ZUI), UIW, ui1); text('5G', 0.0045, (0.027, 0.0685, ZUI), UIG, ui1)
cyl('avatar', 0.0125, 0.0006, (0, 0.04, ZUI), UIV, ui1); text('N', 0.012, (0, 0.04, ZUI + 0.0006), UIW, ui1)
text('Nora (me)', 0.0092, (0, 0.019, ZUI), UIW, ui1); text('your own number', 0.0046, (0, 0.009, ZUI), UIG, ui1)
call_txt = text('Incoming call...', 0.0048, (0, -0.004, ZUI), UIGR, ui1)
BARS = []
for i in range(28):
    b_ = box('bar', (0.0012, 1, 0.0004), (-0.027 + i * 0.002, -0.026, ZUI), UIW, ui1, bevel=0); BARS.append(b_)
BARG = []
for i in range(28):
    b_ = box('barg', (0.0012, 1, 0.0005), (-0.027 + i * 0.002, -0.026, ZUI + 0.0002), UIGR, ui1, bevel=0); BARG.append(b_)
cyl('playbtn', 0.0095, 0.0006, (0.017, -0.05, ZUI), UIGR, ui1); cyl('nobtn', 0.0095, 0.0006, (-0.017, -0.05, ZUI), emit('ui_r', (1.0, 0.15, 0.12), 3.0), ui1)

tcount = text('', 0.0046, (0.024, -0.038, ZUI), UIG, ui1)
L_key = light_area('L_key', (1.5, 0.7, 1.0), (1.2, 1.12, 0.63), 0.0, (0.55, 0.68, 1.0), 0.5)
text('3:07', 0.024, (0, 0.04, ZUI), UIW, ui2); text('Thursday', 0.0052, (0, 0.021, ZUI), UIG, ui2)
card = empty('card', (0, -0.012, 0), ui2)
box('cardbg', (0.064, 0.026, 0.0005), (0, 0, ZUI), UIC, card, bevel=0)
cyl('cardav', 0.0052, 0.0005, (-0.0235, 0.0035, ZUI + 0.0005), UIGR, card); text('A', 0.006, (-0.0235, 0.0035, ZUI + 0.001), UIW, card)
text('Adam', 0.0056, (-0.0155, 0.0052, ZUI + 0.0006), UIW, card, align='LEFT'); text('now', 0.0038, (0.027, 0.0056, ZUI + 0.0006), UIG, card, align='RIGHT')
text("I'm outside. Come down.", 0.0045, (-0.0155, -0.0045, ZUI + 0.0006), UIW, card, align='LEFT')
L_rig = light_area('L_rig', (30.0, -0.2, 0.5), (30, 0, 0), 3.0, (0.95, 0.92, 1.0), 0.6)

# ---------- lights and camera ----------
world = bpy.data.worlds.new('w'); S.world = world; world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.003, 0.005, 0.011, 1)
L_moon = light_area('L_moon', (-2.6, 5.5, 4.2), ((WX0 + WX1) / 2, 1.6, 1.45), 2600, (0.38, 0.55, 1.0), 1.2)
L_fill = light_area('L_fill', (-0.6, -2.6, 2.3), (0, 0.6, 0.9), 60, (0.32, 0.45, 0.95), 2.5)
L_warm = light_area('L_warm', (0.3, 1.45, 1.5), (0.0, 0.7, 1.0), 14.0, (1.0, 0.6, 0.25), 1.2, 0.2)
L_phone = light_area('L_phone', (0, 0, 0), (0, 1, 0), 1.0, (0.86, 0.9, 1.0), 0.09, 0.16)
L_table = light_area('L_table', (0.9, 1.13, 0.6), (0.9, 1.13, 2.0), 0.0, (0.55, 0.7, 1.0), 0.1, 0.16)
car_d = bpy.data.lights.new('car', 'SPOT'); car_d.energy = 0; car_d.color = (1.0, 0.9, 0.72); car_d.spot_size = R(34); car_d.spot_blend = 0.5; car_d.shadow_soft_size = 0.12
L_car = bpy.data.objects.new('car', car_d); COL.objects.link(L_car)
cam_d = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cam_d); COL.objects.link(cam); S.camera = cam
cam_d.dof.use_dof = True; cam_d.clip_start = 0.02

def aim(o, loc, target):
    o.location = loc; o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()


# =====================  PART 2: WHO IS IN THE CAR  =====================
for o_ in bpy.data.objects:
    if o_.type == 'FONT' and o_.data.body == '3:07': o_.data.body = '3:08'
msg_txt = next(o_ for o_ in bpy.data.objects if o_.type == 'FONT' and o_.data.body.startswith("I'm outside"))
# the call screen: she calls Adam
ui3 = empty('ui3', (0, 0, -3), RP)
text('3:08', 0.0062, (-0.026, 0.0685, ZUI), UIW, ui3); text('5G', 0.0045, (0.027, 0.0685, ZUI), UIG, ui3)
cyl('avatar3', 0.0125, 0.0006, (0, 0.04, ZUI), UIGR, ui3); text('A', 0.012, (0, 0.04, ZUI + 0.0006), UIW, ui3)
text('Adam', 0.0092, (0, 0.019, ZUI), UIW, ui3); text('mobile', 0.0046, (0, 0.009, ZUI), UIG, ui3)
call3 = text('calling...', 0.0052, (0, -0.005, ZUI), UIGR, ui3)
cyl('endbtn', 0.0095, 0.0006, (0, -0.05, ZUI), emit('ui_r3', (1.0, 0.15, 0.12), 3.0), ui3)

# the street, seen from her window (built far from the room)
SX = 60.0
ST = empty('street', (SX, 0, 0))
ASPH = mat('asph', (0.035, 0.037, 0.045), 0.55); SIDEW = mat('sidew', (0.16, 0.16, 0.17), 0.8); CARP = mat('carp', (0.02, 0.05, 0.11), 0.25, metal=0.6, coat=1.0)
COAT = mat('coat', (0.008, 0.008, 0.01), 0.9); FACE2 = mat('face2', (0.5, 0.42, 0.38), 0.6)
box('road', (40, 16, 0.1), (0, 3, -0.05), ASPH, ST, bevel=0)
box('walk', (40, 3.0, 0.16), (0, -3.2, 0.08), SIDEW, ST, bevel=0.02)
for i in range(-6, 7): box('dash', (1.4, 0.12, 0.01), (i * 3.0, 5.2, 0.006), emit('dashm', (0.5, 0.5, 0.45), 0.25), ST, bevel=0)
for i in range(-3, 4): box('slab', (0.03, 3.0, 0.005), (i * 2.5, -3.2, 0.163), ASPH, ST, bevel=0)
CAR = empty('carrig', (0.2, 1.0, 0), ST); CAR.rotation_euler = (0, 0, R(90))          # the nose points at the building
box('c_body', (4.3, 1.8, 0.62), (0, 0, 0.55), CARP, CAR, bevel=0.14)
box('c_cabin', (2.3, 1.6, 0.5), (0.3, 0, 1.06), GLASS, CAR, bevel=0.18)
for sx in (-1.35, 1.35):
    for sy in (-0.9, 0.9): cyl('wheel', 0.33, 0.26, (sx, sy, 0.33), DARK, CAR, rot=(R(90), 0, 0))
HEADM = emit('headm', (1.0, 0.92, 0.75), 40.0); TAILM = emit('tailm', (1.0, 0.05, 0.03), 6.0)
for sy in (-0.6, 0.6):
    box('c_head', (0.04, 0.34, 0.14), (-2.16, sy, 0.62), HEADM, CAR, bevel=0.01); box('c_tail', (0.04, 0.3, 0.1), (2.16, sy, 0.68), TAILM, CAR, bevel=0.01)
HINGE = empty('hinge', (-0.55, -0.91, 0.62), CAR)
box('c_door', (1.05, 0.05, 0.56), (0.52, 0, 0), CARP, HINGE, bevel=0.02)
hl_d = bpy.data.lights.new('carbeam', 'SPOT'); hl_d.energy = 1300; hl_d.color = (1.0, 0.9, 0.72); hl_d.spot_size = R(70); hl_d.spot_blend = 0.6
L_beam = bpy.data.objects.new('carbeam', hl_d); COL.objects.link(L_beam); aim(L_beam, (SX + 0.2, 1.0 - 2.3, 0.65), (SX + 0.2, -6, 0.2))
MAN = empty('man', (0, 0, -5), ST)
cyl('m_body', 0.2, 1.3, (0, 0, 0.7), COAT, MAN, bevel=0.08); sphere('m_sh', 1, (0, 0, 1.3), COAT, MAN, scale=(0.3, 0.2, 0.14))
MHEAD = empty('m_head', (0, 0, 1.55), MAN)
sphere('m_skull', 0.13, (0, 0, 0), COAT, MHEAD); sphere('m_face', 1, (0, -0.075, 0.0), FACE2, MHEAD, scale=(0.085, 0.07, 0.105))
L_st = light_area('L_st', (SX - 4, -3, 11), (SX, 1, 0), 650, (0.36, 0.5, 1.0), 6.0)
L_lamp = light_area('L_lamp', (SX + 3.6, -2.6, 5.5), (SX + 2.2, -0.6, 0), 800, (1.0, 0.68, 0.33), 0.5)

n1, n2, n3, n4, n5, n6, n7, n8, n9 = (LN['n%d' % i] for i in range(1, 10)); d1, d2, d3, d4, d5 = (LN['d%d' % i] for i in range(1, 6))
SLAM = EV['slam']; PICK = EV['pick']; TXT2 = EV['text']
CUTS = [(EV['horn'] + 0.75, 'E2'), (n1['t0'] + 2.3, 'T1'), (n2['t0'] - 0.3, 'B'), (n3['t0'] - 0.3, 'ST'), (EV['ring'] - 0.3, 'C2'), (d1['t0'] + 0.7, 'CALL'),
        (d2['t0'] - 0.1, 'C2'), (n5['t0'] - 0.1, 'B'), (d3['t0'] - 0.1, 'D'), (d3['t0'] + 2.3, 'CALL'), (d4['t0'] - 0.1, 'C2'), (n7['t0'] - 0.4, 'B'),
        (n7['t1'] + 0.1, 'E3'), (d5['t0'] - 0.2, 'ST'), (TXT2 - 0.1, 'D'), (n9['t0'] + 0.4, 'T2'), (EV['end'] - 0.3, 'E3'), (1e9, 'E2')]
def shot_at(t):
    a = 0.0
    for b, name in CUTS:
        if t < b: return name, a, min(b, DUR)
        a = b
BLINKS = [2.1 + 3.4 * i + 0.6 * math.sin(i * 2.3) for i in range(20)]

def pose(t):
    f = min(len(MOUTH) - 1, int(round(t * FPS))); talk = MOUTH[f]
    sh, s0, s1 = shot_at(t); k = sm(s0, s1, t)
    fear = min(1.0, 0.25 + 0.3 * sm(n2['t0'], n2['t1'], t) + 0.25 * sm(n5['t0'], n5['t1'], t) + 0.3 * sm(n7['t0'] - 0.3, n7['t1'], t))
    shock = max(sm(n2['t0'] - 0.2, n2['t0'] + 0.3, t) * (1 - sm(n3['t0'] - 0.4, n3['t0'] + 0.4, t)), sm(d3['t0'] + 1.6, d3['t0'] + 2.2, t) * (1 - sm(n6['t0'], n6['t0'] + 0.8, t)) * 0.6, sm(SLAM - 0.1, SLAM + 0.25, t))
    turn = over(n2['t0'] - 0.7, n2['t0'] + 0.1, t, 1.2) * (1 - sm(n3['t0'] - 0.5, n3['t0'] + 0.1, t)) + over(SLAM - 0.3, SLAM + 0.4, t, 1.2) * (1 - sm(d5['t0'] + 0.4, d5['t0'] + 1.2, t))
    listen = max(sm(d1['t0'], d1['t0'] + 0.5, t) * (1 - sm(n4['t0'] - 0.3, n4['t0'], t)), sm(d4['t0'], d4['t0'] + 0.5, t) * (1 - sm(n7['t0'] - 0.5, n7['t0'], t)))   # eyes down on the phone while he talks
    breath = math.sin(t * 2 * math.pi / (4.2 - 2.0 * fear))
    clock_txt.data.body = '3:08'; bsdf(DIG).inputs['Emission Strength'].default_value = 7.0
    root.location = (0, 0.78, 0)
    torso.rotation_euler = (R(-6 + 5 * fear + 1.2 * breath), 0, R(-24 * min(1.05, turn)))
    torso.scale = (1 + 0.012 * breath, 1 + 0.02 * breath, 1)
    hx = 20 - 6 * fear * (1 - shock) - 10 * shock - 12 * min(1, turn) + 7 * listen
    hz = 3 * math.sin(t * 0.7) * (1 - shock) - 62 * min(1.06, turn) + 2.5 * math.sin(t * 2.1) * fear
    head.rotation_euler = (R(hx), 0, R(hz))
    blink = 0.0
    for b0 in BLINKS: blink = max(blink, sm(b0, b0 + 0.07, t) * (1 - sm(b0 + 0.1, b0 + 0.22, t)))
    lid = mix(-42 - 10 * fear - 16 * shock + 14 * listen, 36, blink)
    lx = (11 - 3 * fear + 5 * listen) * (1 - shock) + 3 * shock + 6 * min(1, turn)
    lz = 2 * math.sin(t * 5.1) * (1 - shock) - 22 * min(1, turn)
    if sh == 'E3': lx, lz = 2, -5
    if sh == 'D' and t < d5['t0']: lx = 3            # she looks up from the phone while she tells him about the car
    for e in EYES:
        e['lid'].rotation_euler = (R(lid), 0, 0)
        e['low'].rotation_euler = (R(80 + 4 * shock), 0, 0)
        e['look'].rotation_euler = (R(lx), 0, R(lz))
        e['pupil'].scale = tuple(v_ * (1 - 0.32 * shock) for v_ in (1, 0.15, 1))
        e['brow'].location.z = e['browz'] + 0.004 + 0.009 * fear + 0.012 * shock
        e['brow'].rotation_euler = (0, R(e['sx'] * (-2 - 13 * fear - 6 * shock)), 0)
    op = 0.0022 + 0.014 * talk + 0.007 * shock
    wd = 0.026 - 0.005 * talk - 0.003 * shock
    mouth.scale = (wd, 0.02, op); teeth.scale = (1, 1, 1 if op > 0.009 else 0.01)
    lipU.location.z = LIPU_Z + op * 0.35; lipD.location.z = LIPD_Z - op * 0.95
    lipU.scale = (wd + 0.003, 0.012, 0.0042); lipD.scale = (wd - 0.001, 0.012, 0.005)
    bpy.context.view_layer.update()
    TM = torso.matrix_world; HM = head.matrix_world
    face = HM @ (HC + Vector((0, -0.17, 0.0))); eye = HM @ (HC + Vector((0, -0.15, 0.01)))
    # the phone in her hand: it trembles a little more as she gets scared
    ph = Vector((-0.045 + 0.003 * math.sin(t * 23) * fear, 0.44 + 0.03 * fear, 0.9 - 0.02 * fear + 0.004 * breath + 0.003 * math.sin(t * 31) * fear))
    PHONE.location = ph
    PHONE.rotation_euler = (HM @ (HC + Vector((0, -0.15, 0.01))) - ph).to_track_quat('Y', 'Z').to_euler() if turn < 0.05 else PHONE.rotation_euler
    if turn < 0.05: PHONE.rotation_euler.rotate_axis('Y', R(-6))
    bpy.context.view_layer.update()
    hl = PHONE.matrix_world @ Vector((-0.012, -0.022, -0.035))
    hr = Vector((0.2, 0.36, 0.69)).lerp(Vector((0.13, 0.42, 0.75)), fear)
    shL = TM @ Vector((-0.152, -0.005, 0.365)); shR = TM @ Vector((0.152, -0.005, 0.365))
    elL = Vector((-0.33, 0.6, 0.72)); elR = Vector((0.36, 0.62, 0.74))
    set_tube(armL, [shL, elL, hl + (elL - hl).normalized() * 0.05]); set_tube(armR, [shR, elR, hr + (elR - hr).normalized() * 0.05])
    handL.location = hl; handR.location = hr
    handL.rotation_euler = PHONE.rotation_euler.copy(); handL.rotation_euler.rotate_axis('X', R(90)); handL.rotation_euler.rotate_axis('Z', R(180))
    handR.rotation_euler = Euler((R(-8), 0, R(18)))
    bsdf(SCR_T).inputs['Emission Strength'].default_value = 0; L_table.data.energy = 0; PH_TABLE.location = (0, 0, -5)
    flick = 1.0 + 0.06 * math.sin(t * 9.0) * math.sin(t * 3.1)
    boost = 1.0 + 0.5 * sm(TXT2, TXT2 + 0.1, t) * (1 - sm(TXT2 + 1.0, TXT2 + 1.6, t))
    L_phone.location = PHONE.matrix_world @ Vector((0, 0.02, 0)); L_phone.rotation_euler = (eye - L_phone.location).to_track_quat('-Z', 'Y').to_euler()
    L_phone.data.energy = 1.25 * flick * boost; bsdf(SCR_H).inputs['Emission Strength'].default_value = 3.0 * flick * boost
    # the car is parked outside: its headlights stay on her window and ceiling
    aim(L_car, (-1.3, 5.2, -0.9), ((WX0 + WX1) / 2, 1.6, 1.42)); car_d.energy = 8000 * (1 + 0.03 * math.sin(t * 46))
    # the street: the door opens, someone gets out, the door slams, he looks up at her window
    opn = sm(SLAM - 0.75, SLAM - 0.4, t) * (1 - sm(SLAM - 0.08, SLAM, t))
    HINGE.rotation_euler = (0, 0, R(-62 * opn))
    out_ = sm(SLAM - 0.5, SLAM + 0.1, t); walk = sm(n8['t1'], n8['t1'] + 3.0, t)
    MAN.location = (0.2 + 1.55 + 0.25 * out_, 1.0 - 0.3 - 1.4 * walk, mix(-0.55, 0, out_)) if t > SLAM - 0.5 else (0, 0, -5)
    lookup = sm(n8['t0'] + 0.1, n8['t0'] + 0.7, t)
    MAN.rotation_euler = (0, 0, R(mix(70, 12, lookup))); MHEAD.rotation_euler = (R(-48 * lookup), 0, 0)
    # camera
    cam_d.sensor_width = 36; L_key.data.energy = 0
    ui1.location = (0, 0, -3); ui2.location = (0, 0, -3); ui3.location = (0, 0, -3)
    if sh == 'B':
        aim(cam, (0.3 - 0.05 * k, -1.05 + 0.2 * k, 1.1), face + Vector((0, 0, -0.1))); cam_d.lens = 56; cam_d.dof.aperture_fstop = 2.2
        cam_d.dof.focus_distance = (eye - cam.location).length
    elif sh in ('T1', 'T2', 'CALL'):
        RP.rotation_euler = (R(3), R(-4), R(-7)); shake = 0
        if sh == 'CALL':
            ui3.location = (0, 0, 0); on = t >= PICK
            call3.data.body = ('0:%02d' % int(t - PICK)) if on else 'calling' + '.' * (1 + int(t * 2.5) % 3)
        else:
            ui2.location = (0, 0, 0)
            msg_txt.data.body = "I'm outside. Come down." if sh == 'T1' else "I can see you."
            a0 = s0 if sh == 'T1' else TXT2
            card.location = (0, mix(0.1, -0.012, over(a0, a0 + 0.35, t, 1.4)), 0)
            shake = 0.0014 * math.sin(t * 200) if (sh == 'T2' and ((t - TXT2) % 0.55) < 0.36 and t < TXT2 + 1.0) else 0
        RP.location = (shake, 0, 0.02)
        aim(cam, (30.012, -0.045 + 0.01 * k, 0.262 - 0.02 * k), (30.0, 0.0, 0.02)); cam_d.lens = 50; cam_d.dof.aperture_fstop = 2.8
        cam_d.dof.focus_distance = (Vector((30, 0, 0.02)) - cam.location).length
    elif sh == 'C2':
        aim(cam, (-0.72 + 0.08 * k, -0.28 + 0.08 * k, 1.25), face + Vector((-0.075, 0.055, 0.0))); cam_d.lens = 50; cam_d.dof.aperture_fstop = 2.0
        cam_d.dof.focus_distance = (eye - cam.location).length
    elif sh == 'D':
        aim(cam, (0.05 - 0.03 * k, mix(-0.85, -0.5, k), 1.3 - 0.03 * k), face + Vector((0, 0, 0.0))); cam_d.lens = 72; cam_d.dof.aperture_fstop = 2.0
        cam_d.dof.focus_distance = (eye - cam.location).length
    elif sh == 'E3':
        fw = HM.to_3x3() @ Vector((0, -1, 0)); sd = HM.to_3x3() @ Vector((1, 0, 0))
        aim(cam, face + fw * (1.0 - 0.1 * k) + sd * 0.12 + Vector((0, 0, 0.02)), face + Vector((0, 0, -0.01))); cam_d.lens = 62; cam_d.dof.aperture_fstop = 2.0
        cam_d.dof.focus_distance = (eye - cam.location).length
        aim(L_key, face + fw * 1.4 - sd * 0.5 + Vector((0, 0, 0.5)), face); L_key.data.energy = 9.0 * (1 + 0.03 * math.sin(t * 46))
    elif sh == 'ST':
        sway = Vector((0.05 * math.sin(t * 1.3), 0, 0.04 * math.sin(t * 1.7)))
        aim(cam, Vector((SX + 0.9, -7.2, 9.0 - 0.5 * k)) + sway, (SX + 0.5, 0.4 - 0.5 * k, 0.5)); cam_d.lens = mix(40, 46, k); cam_d.dof.aperture_fstop = 8.0
        cam_d.dof.focus_distance = 11.5
    else:
        aim(cam, (0.62 - 0.07 * k, -2.25 + 0.3 * k, 1.22), (-0.18, 0.95, 1.2)); cam_d.lens = 30; cam_d.dof.aperture_fstop = 3.5
        cam_d.dof.focus_distance = (eye - cam.location).length

os.makedirs(OUT, exist_ok=True)
for f in range(F0, F1 + 1):
    pose(f / FPS)
    S.render.filepath = os.path.join(OUT, 'f%04d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('FRAME DONE', f, flush=True)
