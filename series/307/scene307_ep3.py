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



# =====================  PART 3: THE DOOR  =====================
for o_ in bpy.data.objects:
    if o_.type == 'FONT' and o_.data.body == '3:07': o_.data.body = '3:09'
# the call screen: she calls 911
ui3 = empty('ui3', (0, 0, -3), RP)
text('3:09', 0.0062, (-0.026, 0.0685, ZUI), UIW, ui3); text('5G', 0.0045, (0.027, 0.0685, ZUI), UIG, ui3)
UIR = emit('ui_r3', (1.0, 0.15, 0.12), 3.0)
cyl('avatar3', 0.0125, 0.0006, (0, 0.04, ZUI), UIR, ui3); text('SOS', 0.0075, (0, 0.04, ZUI + 0.0006), UIW, ui3)
text('911', 0.013, (0, 0.017, ZUI), UIW, ui3); text('Emergency call', 0.0046, (0, 0.005, ZUI), UIG, ui3)
call3 = text('calling...', 0.0052, (0, -0.008, ZUI), UIGR, ui3)
cyl('endbtn', 0.0095, 0.0006, (0, -0.05, ZUI), UIR, ui3)

# her front door, seen from inside the dark apartment (built far from the bedroom)
DX = -60.0
DR = empty('doorset', (DX, 0, 0))
WALLM = mat('d_wall', (0.20, 0.19, 0.20), 0.9); WOOD = mat('d_wood', (0.16, 0.085, 0.045), 0.45, coat=0.3); FRAME = mat('d_frame', (0.42, 0.40, 0.37), 0.6)
FLOORM = mat('d_floor', (0.13, 0.085, 0.055), 0.35, coat=0.4); BRASS = mat('d_brass', (0.75, 0.55, 0.22), 0.3, metal=1.0); HALLM = mat('d_hall', (0.5, 0.47, 0.42), 0.9)
box('d_floor', (8, 10, 0.1), (0, -1, -0.05), FLOORM, DR, bevel=0)
DW, DH, GAPZ = 0.92, 2.05, 0.022           # door width, height, and the gap under it
for sx in (-1, 1): box('d_wallside', (3.0, 0.14, 2.8), (sx * (DW / 2 + 0.06 + 1.5), 0, 1.4), WALLM, DR, bevel=0)
box('d_walltop', (DW + 0.12, 0.14, 2.8 - DH - 0.06), (0, 0, DH + 0.06 + (2.8 - DH - 0.06) / 2), WALLM, DR, bevel=0)
for sx in (-1, 1): box('d_jamb', (0.07, 0.17, DH + 0.06), (sx * (DW / 2 + 0.035), 0, (DH + 0.06) / 2), FRAME, DR, bevel=0.008)
box('d_head', (DW + 0.14, 0.17, 0.07), (0, 0, DH + 0.06), FRAME, DR, bevel=0.008)
box('d_ceil', (8, 10, 0.1), (0, -1, 2.85), WALLM, DR, bevel=0)
DOOR = empty('door_hinge', (-DW / 2, 0, 0), DR)                       # hinge on the left; the door opens into the room
box('d_panel', (DW - 0.006, 0.045, DH - GAPZ), (DW / 2, -0.02, GAPZ + (DH - GAPZ) / 2), WOOD, DOOR, bevel=0.004)
for z0, hh in ((0.28, 0.62), (1.08, 0.8)): box('d_inset', (DW - 0.26, 0.012, hh), (DW / 2, -0.046, z0 + hh / 2), WOOD, DOOR, bevel=0.012)
PEEP = emit('d_peep', (1.0, 0.8, 0.5), 5.0)
cyl('d_peepring', 0.016, 0.012, (DW / 2, -0.046, 1.52), BRASS, DOOR, rot=(R(90), 0, 0)); cyl('d_peep', 0.008, 0.014, (DW / 2, -0.047, 1.52), PEEP, DOOR, rot=(R(90), 0, 0))
HX = DW - 0.09                                                          # lock side
box('d_plate', (0.05, 0.008, 0.2), (HX, -0.047, 1.0), BRASS, DOOR, bevel=0.003)
HANDLE = empty('d_handle', (HX, -0.055, 1.02), DOOR)
cyl('d_hstem', 0.011, 0.05, (0, -0.02, 0), BRASS, HANDLE, rot=(R(90), 0, 0)); box('d_lever', (0.13, 0.018, 0.02), (-0.055, -0.045, 0), BRASS, HANDLE, bevel=0.008)
cyl('d_boltring', 0.03, 0.012, (HX, -0.047, 1.2), BRASS, DOOR, rot=(R(90), 0, 0))
BOLT = empty('d_bolt', (HX, -0.056, 1.2), DOOR)
box('d_thumb', (0.014, 0.022, 0.052), (0, -0.008, 0), BRASS, BOLT, bevel=0.004)
# the chain: a rail on the door, links, a plate on the frame
box('d_rail', (0.16, 0.012, 0.03), (HX - 0.1, -0.048, 1.42), BRASS, DOOR, bevel=0.003)
box('d_chplate', (0.035, 0.012, 0.06), (DW / 2 + 0.035, -0.092, 1.42), BRASS, DR, bevel=0.003)
LINKS = [torus('d_link%d' % i, 0.011, 0.0028, (0, 0, 0), BRASS, DR) for i in range(11)]
# the hallway behind the door: bright, so the light comes in under the door; his shoes cut it
box('h_floor', (8, 3, 0.1), (0, 1.6, -0.05), HALLM, DR, bevel=0)
box('h_back', (8, 0.1, 2.8), (0, 3.0, 1.4), HALLM, DR, bevel=0)
SHOE = mat('shoe', (0.004, 0.004, 0.005), 0.5)
FEET = [box('shoe%d' % i, (0.11, 0.3, 0.1), (0, 0, -3), SHOE, DR, bevel=0.03) for i in range(2)]
BODYM = box('h_man', (0.5, 0.25, 1.8), (0, 0, -5), SHOE, DR, bevel=0.05)
L_hall = light_area('L_hall', (DX, 0.7, 0.012), (DX, -2.0, 0.012), 0.0, (1.0, 0.72, 0.4), 1.6, 0.02)
L_hall2 = light_area('L_hall2', (DX + 0.2, 1.3, 2.6), (DX, 0.6, 0), 260, (1.0, 0.75, 0.45), 1.0)
L_droom = light_area('L_droom', (DX + 1.6, -3.2, 2.2), (DX, 0, 1.1), 80, (0.34, 0.48, 1.0), 2.0)
L_dkey = light_area('L_dkey', (DX + 0.9, -1.2, 1.5), (DX + HX - DW / 2, 0, 1.2), 0.0, (0.55, 0.68, 1.0), 0.4)

n1, n2, n3, n4, n5, n6 = (LN['n%d' % i] for i in range(1, 7)); o1, o2, o3, o4 = (LN['o%d' % i] for i in range(1, 5)); m1, m2 = LN['m1'], LN['m2']
PICK = EV['pick']; DING = EV['ding']; KNOCK = EV['knock']; KEYS = EV['keys']; KEY = EV['key']; TURN = EV['turn']; STEPS = EV['steps']; LOCK = EV['lock']
CUTS = [(n1['t0'] - 0.25, 'DOOR'), (EV['dial'] - 0.3, 'B'), (o1['t1'] + 0.15, 'CALL'), (n2['t0'] + 3.4, 'C2'), (n2['t1'] + 0.1, 'D'), (o2['t1'] + 0.1, 'CALL'), (n3['t1'] + 0.15, 'B'),
        (DING - 0.2, 'E3'), (n4['t1'] + 0.1, 'D'), (m1['t0'] + 1.6, 'GAP'), (m1['t1'] + 0.3, 'DOOR'), (n5['t1'] + 0.2, 'D'), (o4['t1'] + 0.1, 'CALL'), (m2['t1'] + 0.4, 'PEEP'),
        (n6['t1'] + 0.35, 'B'), (EV['end'] - 0.2, 'LOCK'), (1e9, 'DOOR')]
def shot_at(t):
    a = 0.0
    for b, name in CUTS:
        if t < b: return name, a, min(b, DUR)
        a = b
BLINKS = [2.1 + 3.4 * i + 0.6 * math.sin(i * 2.3) for i in range(24)]

def pose(t):
    f = min(len(MOUTH) - 1, int(round(t * FPS))); talk = MOUTH[f]
    sh, s0, s1 = shot_at(t); k = sm(s0, s1, t)
    fear = min(1.0, 0.4 + 0.2 * sm(DING, DING + 0.6, t) + 0.25 * sm(KNOCK, KNOCK + 0.4, t) + 0.25 * sm(KEYS, KEYS + 0.8, t))
    shock = max(sm(DING + 0.05, DING + 0.4, t) * (1 - sm(n4['t1'], n4['t1'] + 1.0, t)), sm(KNOCK, KNOCK + 0.2, t) * (1 - sm(n5['t0'] - 0.2, n5['t1'], t)) * 0.9,
                sm(KEYS + 0.1, KEYS + 0.6, t) * (1 - sm(n6['t0'], n6['t0'] + 0.6, t)) * 0.7, sm(KEY, KEY + 0.3, t))
    # she turns her head to the front door (to her right) when she hears something there
    turn = max(over(DING + 0.1, DING + 0.7, t, 1.2) * (1 - sm(n4['t0'] + 0.2, n4['t0'] + 0.9, t)), over(KNOCK + 0.05, KNOCK + 0.5, t, 1.2) * (1 - sm(n5['t0'] - 0.5, n5['t0'], t)),
               sm(m2['t0'], m2['t0'] + 0.5, t) * (1 - sm(n6['t0'] - 0.4, n6['t0'] + 0.1, t)), sm(KEY - 0.1, KEY + 0.4, t)) * 0.55
    listen = max(sm(o1['t0'], o1['t0'] + 0.4, t) * (1 - sm(n2['t0'] - 0.3, n2['t0'], t)), sm(o3['t0'], o3['t0'] + 0.5, t) * (1 - sm(DING - 0.2, DING, t))) * 0.6
    breath = math.sin(t * 2 * math.pi / (4.2 - 2.4 * fear))
    clock_txt.data.body = '3:09'; bsdf(DIG).inputs['Emission Strength'].default_value = 7.0
    root.location = (0, 0.78, 0)
    torso.rotation_euler = (R(-6 + 5 * fear + 1.4 * breath), 0, R(20 * min(1.05, turn)))
    torso.scale = (1 + 0.012 * breath, 1 + 0.024 * breath, 1)
    hx = 20 - 6 * fear * (1 - shock) - 10 * shock - 12 * min(1, turn) + 7 * listen
    hz = 3 * math.sin(t * 0.7) * (1 - shock) + 58 * min(1.06, turn) + 2.5 * math.sin(t * 2.1) * fear
    head.rotation_euler = (R(hx), 0, R(hz))
    blink = 0.0
    for b0 in BLINKS: blink = max(blink, sm(b0, b0 + 0.07, t) * (1 - sm(b0 + 0.1, b0 + 0.22, t)))
    lid = mix(-42 - 10 * fear - 16 * shock + 14 * listen, 36, blink)
    lx = (9 - 3 * fear + 5 * listen) * (1 - shock) + 3 * shock + 4 * min(1, turn)
    lz = 2 * math.sin(t * 5.1) * (1 - shock) + 24 * min(1, turn)
    if sh == 'E3' and turn < 0.05: lx, lz = 2, -5
    if sh == 'D' and turn < 0.05: lx = 3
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
    # the phone: at her ear side while she talks to 911 would hide her face, so she holds it in front of her on speaker; it trembles
    ph = Vector((-0.045 + 0.004 * math.sin(t * 23) * fear, 0.44 + 0.03 * fear, 0.9 - 0.02 * fear + 0.004 * breath + 0.004 * math.sin(t * 31) * fear))
    PHONE.location = ph
    PHONE.rotation_euler = (TM @ Vector((0, -0.12, 0.62)) - ph).to_track_quat('Y', 'Z').to_euler(); PHONE.rotation_euler.rotate_axis('Y', R(-6))
    bpy.context.view_layer.update()
    hl = PHONE.matrix_world @ Vector((-0.012, -0.022, -0.035))
    hr = Vector((0.13, 0.42, 0.75))
    shL = TM @ Vector((-0.152, -0.005, 0.365)); shR = TM @ Vector((0.152, -0.005, 0.365))
    elL = Vector((-0.33, 0.6, 0.72)); elR = Vector((0.36, 0.62, 0.74))
    set_tube(armL, [shL, elL, hl + (elL - hl).normalized() * 0.05]); set_tube(armR, [shR, elR, hr + (elR - hr).normalized() * 0.05])
    handL.location = hl; handR.location = hr
    handL.rotation_euler = PHONE.rotation_euler.copy(); handL.rotation_euler.rotate_axis('X', R(90)); handL.rotation_euler.rotate_axis('Z', R(180))
    handR.rotation_euler = Euler((R(-8), 0, R(18)))
    bsdf(SCR_T).inputs['Emission Strength'].default_value = 0; L_table.data.energy = 0; PH_TABLE.location = (0, 0, -5)
    flick = 1.0 + 0.06 * math.sin(t * 9.0) * math.sin(t * 3.1)
    L_phone.location = PHONE.matrix_world @ Vector((0, 0.02, 0)); L_phone.rotation_euler = (eye - L_phone.location).to_track_quat('-Z', 'Y').to_euler()
    L_phone.data.energy = 1.25 * flick; bsdf(SCR_H).inputs['Emission Strength'].default_value = 3.0 * flick
    aim(L_car, (-1.3, 5.2, -0.9), ((WX0 + WX1) / 2, 1.6, 1.42)); car_d.energy = 8000 * (1 + 0.03 * math.sin(t * 46))
    # the door: the chain hangs between the frame plate and the rail; when the lock turns, the door opens until the chain stops it
    opn = over(TURN + 0.35, TURN + 0.9, t, 1.15)
    DOOR.rotation_euler = (0, 0, R(-5.2 * opn))
    BOLT.rotation_euler = (0, R(90 * (1 - sm(LOCK, LOCK + 0.12, t)) + 90 * sm(TURN - 0.05, TURN + 0.2, t)), 0)
    HANDLE.rotation_euler = (0, R(-28 * sm(TURN + 0.25, TURN + 0.45, t)), 0)
    bpy.context.view_layer.update()
    DRI = DR.matrix_world.inverted()
    p0 = Vector((DW / 2 + 0.035, -0.1, 1.42)); p1 = DRI @ (DOOR.matrix_world @ Vector((HX - 0.16, -0.058, 1.42)))
    sag = 0.085 * (1 - 0.93 * opn); chain_on = sm(LOCK + 0.4, LOCK + 0.75, t)
    for i, ln in enumerate(LINKS):
        u = i / (len(LINKS) - 1); p = p0.lerp(p1, u * chain_on); p.z -= sag * 4 * u * (1 - u) * chain_on + (1 - chain_on) * 0.11 * u
        ln.location = p; ln.rotation_euler = (R(90), 0, R(90 if i % 2 else 0))
    # the man in the hallway: his shoes stop the light under the door, his eye covers the peephole
    arrive = sm(KNOCK - 1.3, KNOCK - 0.5, t)
    for i, fo in enumerate(FEET):
        fo.location = ((-0.13 + 0.26 * i) + 0.02 * math.sin(t * 0.9 + i), mix(1.6, 0.2, arrive) + 0.012 * math.sin(t * 1.3 + 2 * i), 0.05)
    BODYM.location = (0, mix(1.7, 0.42, arrive), 0.95)
    cover = sm(m2['t0'] - 0.5, m2['t0'] - 0.1, t)
    bsdf(PEEP).inputs['Emission Strength'].default_value = 5.0 * (1 - 0.97 * cover) * (1 - 0.6 * arrive)
    L_hall.data.energy = 30.0; L_dkey.data.energy = 0
    # camera
    cam_d.sensor_width = 36; L_key.data.energy = 0
    ui1.location = (0, 0, -3); ui2.location = (0, 0, -3); ui3.location = (0, 0, -3)
    if sh == 'B':
        aim(cam, (0.3 - 0.05 * k, -1.05 + 0.2 * k, 1.1), face + Vector((0, 0, -0.1))); cam_d.lens = 56; cam_d.dof.aperture_fstop = 2.2
        cam_d.dof.focus_distance = (eye - cam.location).length
    elif sh == 'CALL':
        RP.rotation_euler = (R(3), R(-4), R(-7)); ui3.location = (0, 0, 0); on = t >= PICK
        call3.data.body = ('0:%02d' % int(t - PICK)) if on else 'calling' + '.' * (1 + int(t * 2.5) % 3)
        RP.location = (0.0009 * math.sin(t * 27) , 0.0007 * math.sin(t * 33), 0.02)
        aim(cam, (30.012, -0.045 + 0.01 * k, 0.262 - 0.02 * k), (30.0, 0.0, 0.02)); cam_d.lens = 50; cam_d.dof.aperture_fstop = 2.8
        cam_d.dof.focus_distance = (Vector((30, 0, 0.02)) - cam.location).length
    elif sh == 'C2':
        aim(cam, (-0.72 + 0.08 * k, -0.28 + 0.08 * k, 1.25), face + Vector((-0.075, 0.055, 0.0))); cam_d.lens = 50; cam_d.dof.aperture_fstop = 2.0
        cam_d.dof.focus_distance = (eye - cam.location).length
    elif sh == 'D':
        aim(cam, (0.05 - 0.03 * k, mix(-0.85, -0.6, k), 1.3 - 0.03 * k), HM @ (HC + Vector((0, -0.05, 0.0)))); cam_d.lens = 72; cam_d.dof.aperture_fstop = 2.0
        cam_d.dof.focus_distance = (eye - cam.location).length
    elif sh == 'E3':
        aim(cam, (0.45 - 0.06 * k, -0.75 + 0.1 * k, 1.28), HM @ (HC + Vector((0, -0.05, -0.02)))); cam_d.lens = 62; cam_d.dof.aperture_fstop = 2.0
        cam_d.dof.focus_distance = (eye - cam.location).length
        aim(L_key, (1.0, -1.3, 1.8), face); L_key.data.energy = 7.0
    elif sh == 'DOOR':        # the whole door from inside, slow push in
        aim(cam, (DX + 0.25 - 0.1 * k, -3.3 + 0.5 * k, 1.25), (DX + 0.02, 0, 1.08)); cam_d.lens = mix(44, 50, k); cam_d.dof.aperture_fstop = 5.6; cam_d.dof.focus_distance = 3.0
    elif sh == 'GAP':         # low on the floor: the line of light under the door, and two shadows in it
        aim(cam, (DX + 0.3 - 0.1 * k, -1.5 + 0.25 * k, 0.11), (DX, 0, 0.2)); cam_d.lens = 40; cam_d.dof.aperture_fstop = 4.0; cam_d.dof.focus_distance = 1.4
    elif sh == 'PEEP':        # close on the peephole and the chain
        aim(cam, (DX + 0.2 + 0.03 * k, -1.15 + 0.15 * k, 1.5), (DX + 0.2, 0, 1.47)); cam_d.lens = 35; cam_d.dof.aperture_fstop = 4.0; cam_d.dof.focus_distance = 1.1
        L_dkey.data.energy = 5.0
    elif sh == 'LOCK':        # close on the lock: the thumb piece turns by itself
        aim(cam, (DX + 0.5 - 0.03 * k, -0.75 + 0.08 * k, 1.2), (DX + HX - DW / 2 - 0.02, -0.05, 1.13)); cam_d.lens = 45; cam_d.dof.aperture_fstop = 5.6; cam_d.dof.focus_distance = 0.72
        L_dkey.data.energy = 6.0

os.makedirs(OUT, exist_ok=True)
for f in range(F0, F1 + 1):
    pose(f / FPS)
    S.render.filepath = os.path.join(OUT, 'f%04d.png' % f)
    bpy.ops.render.render(write_still=True)
    print('FRAME DONE', f, flush=True)
