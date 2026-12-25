"""What the two indoor scenes share: camera, lights, floor and render settings. x = right, y = away from the camera, z = up, metres."""
import sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import bpy, math, random, time
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
from lib import *
import lib, car
from world import spot, flat, glow, into

sc = bpy.context.scene


def args(**A):
    for q in sys.argv[sys.argv.index('--') + 1:]:
        k, v = q.split('=', 1)
        A[k] = type(A[k])(v)
    return A


def area(loc, to, sx, sy, e, col=(1, 0.95, 0.9), seen=False, spread=None):
    l = bpy.data.lights.new('area', 'AREA')
    l.shape = 'RECTANGLE'
    l.size, l.size_y, l.energy, l.color = sx, sy, e, col
    if spread:
        l.spread = math.radians(spread)
    l.volume_factor = 0
    o = bpy.data.objects.new('area', l)
    o.location = loc
    o.rotation_euler = (Vector(to) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = seen
    coll(lib.CUR[0]).objects.link(o)
    return o


def dark(name, color):
    """a surface that only gives a little light of its own and mirrors nothing"""
    s = N(name)
    s.t.nodes.remove(s.b)
    s.t.links.new(s.n('Emission', {'Color': (*color, 1), 'Strength': 1}).outputs[0], s.out.inputs[0])
    return s.m


def haze(centre, size, density, aniso=0.45):
    """thin smoke, so lamps draw visible beams"""
    into('Haze')
    s = N('haze')
    s.t.nodes.remove(s.b)
    v = s.n('VolumePrincipled')
    v.inputs['Density'].default_value = density
    v.inputs['Anisotropy'].default_value = aniso
    s.t.links.new(v.outputs[0], s.out.inputs['Volume'])
    box('Haze', centre, size, s.m, 0)


def camera(loc, fov_x, shift=0, aim=None, focus=None, stop=5.6):
    c = bpy.data.cameras.new('c')
    c.sensor_fit = 'HORIZONTAL'
    c.sensor_width = 36
    c.angle_x = fov_x
    c.shift_y = shift
    c.dof.use_dof = True
    c.dof.aperture_fstop = stop
    c.dof.aperture_blades = 9
    c.dof.focus_distance = focus
    o = bpy.data.objects.new('cam', c)
    sc.collection.objects.link(o)
    sc.camera = o
    o.location = loc
    o.rotation_euler = ((Vector(aim) if aim else Vector(loc) + Vector((0, 1, 0))) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def ready(w, h, samples):
    r = sc.render
    r.engine = 'CYCLES'
    pf = bpy.context.preferences.addons['cycles'].preferences
    pf.compute_device_type = 'METAL'
    pf.get_devices()
    for d in pf.devices:
        d.use = d.type == 'METAL'
    cy = sc.cycles
    cy.device = 'GPU'
    cy.samples = samples
    cy.use_adaptive_sampling = True
    cy.adaptive_threshold = 0.01
    cy.use_denoising = True
    cy.denoiser = 'OPENIMAGEDENOISE'
    cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    cy.denoising_use_gpu = True
    cy.max_bounces, cy.glossy_bounces, cy.volume_bounces = 9, 6, 1
    cy.sample_clamp_indirect = 6
    r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100
    r.use_persistent_data = True
    sc.view_settings.view_transform = 'AgX'
    r.image_settings.file_format = 'OPEN_EXR'
    r.image_settings.color_depth = '16'
    sc.world = sc.world or bpy.data.worlds.new('w')
    sc.world.use_nodes = True
    b = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND')
    b.inputs[0].default_value = (0.02, 0.012, 0.013, 1)
    b.inputs[1].default_value = 0.35


def spin(smear, turn=0.0):
    """turns the wheels: smear is how far they go within one exposure, in radians, and turn where they stand"""
    for o in coll('Car').objects:
        if o.name.startswith('Spin'):
            for f in (0, 1, 2):
                o.rotation_euler = (0, (turn + smear / 0.83 * (f - 1)) * (1 if o.parent.name.endswith('R') else -1), 0)
                o.keyframe_insert('rotation_euler', frame=f)
            for l in o.animation_data.action.layers:
                for b in l.strips[0].channelbags:
                    for c in b.fcurves:
                        for k in c.keyframe_points:
                            k.interpolation = 'LINEAR'
    sc.frame_set(1)
    sc.render.use_motion_blur = True
    sc.render.motion_blur_shutter = 0.83


def shoot(path):
    t = time.time()
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print(f'frame {os.path.basename(path)} {time.time() - t:.1f} s', flush=True)
