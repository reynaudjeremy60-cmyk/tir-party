"""Outils communs pour les rendus 3D de Tir Party (Blender / Cycles)."""
import bpy, bmesh, math
from mathutils import Vector, Matrix

ELEV = 6.0  # inclinaison de la caméra, en degrés


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def lin(hexcol):
    h = hexcol.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return out


def setup(w, h, samples=64, transparent=False, ambient=(0.55, 0.65, 1.0), amb_strength=0.5):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    s.cycles.device = 'CPU'
    s.cycles.samples = samples
    s.cycles.use_denoising = True
    s.cycles.max_bounces = 6
    s.render.threads_mode = 'AUTO'
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100
    s.render.film_transparent = transparent
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGBA'
    for vt in ('Khronos PBR Neutral', 'Standard'):
        try:
            s.view_settings.view_transform = vt
            break
        except TypeError:
            pass
    wd = bpy.data.worlds.new('w')
    s.world = wd
    try:
        wd.use_nodes = True
    except Exception:
        pass
    bg = next(n for n in wd.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs[0].default_value = (*ambient, 1)
    bg.inputs[1].default_value = amb_strength
    return s


def camera(cx, cz, width, elev=ELEV):
    cd = bpy.data.cameras.new('cam')
    cd.type = 'ORTHO'
    cd.ortho_scale = width
    cd.clip_end = 200
    ob = bpy.data.objects.new('cam', cd)
    bpy.context.scene.collection.objects.link(ob)
    t = math.radians(elev)
    d = Vector((0, math.cos(t), -math.sin(t)))
    ob.location = Vector((cx, 0, cz)) - d * 40
    ob.rotation_euler = (math.radians(90 - elev), 0, 0)
    bpy.context.scene.camera = ob
    return ob


def principled(m):
    return next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')


def mat(name, color, rough=0.35, coat=0.3, metal=0.0, sheen=0.0, emit=None, strength=0.0):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    b = principled(m)
    b.inputs['Base Color'].default_value = (*lin(color), 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Coat Weight'].default_value = coat
    b.inputs['Sheen Weight'].default_value = sheen
    if emit:
        b.inputs['Emission Color'].default_value = (*lin(emit), 1)
        b.inputs['Emission Strength'].default_value = strength
    return m


def wood(name, c1='#C98B4B', c2='#8E5A2B', scale=1.0):
    m = mat(name, c1, rough=0.4, coat=0.5)
    nt = m.node_tree
    b = principled(m)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (0.25 * scale, 3 * scale, 5 * scale)
    nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = 2.2
    nz.inputs['Detail'].default_value = 8
    nz.inputs['Distortion'].default_value = 1.6
    rp = nt.nodes.new('ShaderNodeValToRGB')
    rp.color_ramp.elements[0].position = 0.35
    rp.color_ramp.elements[0].color = (*lin(c2), 1)
    rp.color_ramp.elements[1].position = 0.7
    rp.color_ramp.elements[1].color = (*lin(c1), 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], nz.inputs['Vector'])
    nt.links.new(nz.outputs[0], rp.inputs[0])
    nt.links.new(rp.outputs[0], b.inputs['Base Color'])
    return m


def dotted(name, base, dot, scale=2.2, radius=0.13, rough=0.9, sheen=0.6):
    """Tissu à pois (pois dessinés sur le plan XZ)."""
    m = mat(name, base, rough=rough, coat=0, sheen=sheen)
    nt = m.node_tree
    b = principled(m)
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (scale, scale, scale)
    fr = nt.nodes.new('ShaderNodeVectorMath'); fr.operation = 'FRACTION'
    sb = nt.nodes.new('ShaderNodeVectorMath'); sb.operation = 'SUBTRACT'; sb.inputs[1].default_value = (0.5, 0.5, 0.5)
    ml = nt.nodes.new('ShaderNodeVectorMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = (1, 0, 1)
    ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'
    lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = radius
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
    mx.inputs['A'].default_value = (*lin(base), 1)
    mx.inputs['B'].default_value = (*lin(dot), 1)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    nt.links.new(mp.outputs['Vector'], fr.inputs[0])
    nt.links.new(fr.outputs['Vector'], sb.inputs[0])
    nt.links.new(sb.outputs['Vector'], ml.inputs[0])
    nt.links.new(ml.outputs['Vector'], ln.inputs[0])
    nt.links.new(ln.outputs['Value'], lt.inputs[0])
    nt.links.new(lt.outputs[0], mx.inputs['Factor'])
    nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    return m


def _finish(bm, name, m, bevel=0.0, seg=3, subsurf=0, loc=(0, 0, 0), rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    if m:
        me.materials.append(m)
    if bevel > 0:
        bv = ob.modifiers.new('bevel', 'BEVEL')
        bv.width = bevel
        bv.segments = seg
        bv.limit_method = 'ANGLE'
        bv.angle_limit = math.radians(40)
    if subsurf:
        ss = ob.modifiers.new('sub', 'SUBSURF')
        ss.levels = ss.render_levels = subsurf
    else:
        wn = ob.modifiers.new('wn', 'WEIGHTED_NORMAL')
        wn.keep_sharp = True
    return ob


def box(name, x0, x1, z0, z1, y0, y1, m, bevel=0.04, seg=3, subsurf=0):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1)
    bmesh.ops.scale(bm, vec=(x1 - x0, y1 - y0, z1 - z0), verts=bm.verts)
    return _finish(bm, name, m, bevel, seg, subsurf, loc=((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))


def cyl(name, loc, r, length, m, axis='Z', verts=48, bevel=0.0, r2=None, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=verts, radius1=r, radius2=r if r2 is None else r2, depth=length)
    e = {'Z': (0, 0, 0), 'X': (0, math.radians(90), 0), 'Y': (math.radians(-90), 0, 0)}[axis]
    return _finish(bm, name, m, bevel, 3, 0, loc=loc, rot=rot if rot else e)


def sphere(name, loc, r, m, scale=(1, 1, 1)):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=24, radius=r)
    bmesh.ops.scale(bm, vec=scale, verts=bm.verts)
    return _finish(bm, name, m, 0, 3, 0, loc=loc)


def prism(name, pts, y0, y1, m, bevel=0.03):
    """Profil 2D (liste de points x,z) extrudé en profondeur."""
    bm = bmesh.new()
    front = [bm.verts.new((x, y0, z)) for x, z in pts]
    back = [bm.verts.new((x, y1, z)) for x, z in pts]
    bm.faces.new(front)
    bm.faces.new(list(reversed(back)))
    n = len(pts)
    for i in range(n):
        bm.faces.new([front[i], back[i], back[(i + 1) % n], front[(i + 1) % n]])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return _finish(bm, name, m, bevel)


def stick(name, a, b, r, m, verts=24, r2=None):
    """Cylindre entre deux points."""
    a, b = Vector(a), Vector(b)
    d = b - a
    ob = cyl(name, (a + b) / 2, r, d.length, m, verts=verts, r2=r2)
    ob.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return ob


def area(loc, target, power, color=(1, 1, 1), size=4.0):
    ld = bpy.data.lights.new('area', 'AREA')
    ld.energy = power
    ld.color = color
    ld.size = size
    ob = bpy.data.objects.new('area', ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return ob


def point(loc, power, color=(1, 1, 1), radius=0.3):
    ld = bpy.data.lights.new('pt', 'POINT')
    ld.energy = power
    ld.color = color
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new('pt', ld)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = loc
    return ob


def hide_from_camera(objs):
    for o in objs:
        o.visible_camera = False


def render(path):
    bpy.context.scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
