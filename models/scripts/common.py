"""Shared helpers for building product models with Blender's Python module (bpy).

Conventions (so models drop straight into scenes):
  * Units are metres, real-world scale.
  * Wall-mounted products: the wall surface is the XZ plane at Y = 0. The product faces -Y
    (towards the viewer); anything behind the wall (in-wall mechanism) has Y > 0.
    Origin = centre of the faceplate on the wall surface.
  * Ceiling-mounted products: the ceiling surface is the XY plane at Z = 0. The product faces -Z.
    Origin = centre of the flange on the ceiling surface.
  * Visible parts live in collection "<product>"; parts hidden behind the wall/ceiling live in
    "<product> - concealed" so scene renders can switch them off.
"""
import math
import os

import bpy  # must be imported before bmesh/mathutils when using the bpy module
import bmesh
from mathutils import Vector

MM = 0.001


# --------------------------------------------------------------------------- scene

def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.unit_settings.system = 'METRIC'
    scene.unit_settings.length_unit = 'MILLIMETERS'
    return scene


def collection(name, parent=None):
    col = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    parent = parent or bpy.context.scene.collection
    if col.name not in parent.children:
        parent.children.link(col)
    return col


def link(obj, col):
    for c in obj.users_collection:
        c.objects.unlink(obj)
    col.objects.link(obj)
    return obj


# --------------------------------------------------------------------------- materials

def material(name, color, roughness=0.5, metallic=0.0, emission=None, emission_strength=0.0,
             coat=0.0, alpha=1.0, transmission=0.0, ior=1.45, specular=0.5):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    bsdf.inputs["IOR"].default_value = ior
    bsdf.inputs["Specular IOR Level"].default_value = specular
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
    if transmission:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if emission is not None:
        bsdf.inputs["Emission Color"].default_value = (*emission, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    if alpha < 1.0:
        bsdf.inputs["Alpha"].default_value = alpha
    mat.diffuse_color = (*color, 1.0)
    return mat


def srgb(hexstr):
    """'#F2F1EC' -> linear RGB tuple."""
    hexstr = hexstr.lstrip('#')
    out = []
    for i in (0, 2, 4):
        c = int(hexstr[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


def assign(obj, mat):
    obj.data.materials.clear()
    obj.data.materials.append(mat)
    return obj


# --------------------------------------------------------------------------- geometry

def _rounded_rect_points(w, h, r, seg):
    r = max(0.0, min(r, w / 2 - 1e-6, h / 2 - 1e-6))
    if r <= 0:
        return [(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)]
    pts = []
    corners = [(w / 2 - r, -h / 2 + r, -90), (w / 2 - r, h / 2 - r, 0),
               (-w / 2 + r, h / 2 - r, 90), (-w / 2 + r, -h / 2 + r, 180)]
    for cx, cy, a0 in corners:
        for i in range(seg + 1):
            a = math.radians(a0 + 90 * i / seg)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def rounded_box(name, w, h, d, r=0.0, seg=8, center=(0, 0, 0), axis='Y', edge_bevel=0.0,
                bevel_segments=3):
    """Prism with a rounded-rectangle footprint.

    axis='Y': footprint in XZ (w along X, h along Z), extruded d along Y (wall products).
    axis='Z': footprint in XY (w along X, h along Y), extruded d along Z.
    center is the centre of the solid.
    """
    pts = _rounded_rect_points(w, h, r, seg)
    bm = bmesh.new()
    front, back = [], []
    for (u, v) in pts:
        if axis == 'Y':
            front.append(bm.verts.new((u, -d / 2, v)))
            back.append(bm.verts.new((u, d / 2, v)))
        else:
            front.append(bm.verts.new((u, v, -d / 2)))
            back.append(bm.verts.new((u, v, d / 2)))
    f1 = bm.faces.new(front)
    f2 = bm.faces.new(list(reversed(back)))
    n = len(pts)
    for i in range(n):
        bm.faces.new((front[i], back[i], back[(i + 1) % n], front[(i + 1) % n]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = center
    if edge_bevel > 0:
        bevel(obj, edge_bevel, bevel_segments)
    smooth(obj)
    return obj


def cylinder(name, radius, depth, center=(0, 0, 0), axis='Z', verts=64, edge_bevel=0.0,
             bevel_segments=3):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=verts,
                          radius1=radius, radius2=radius, depth=depth)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    if axis == 'Y':
        obj.rotation_euler = (math.radians(90), 0, 0)
    elif axis == 'X':
        obj.rotation_euler = (0, math.radians(90), 0)
    obj.location = center
    if edge_bevel > 0:
        bevel(obj, edge_bevel, bevel_segments)
    smooth(obj)
    return obj


def dome(name, radius, height, center=(0, 0, 0), direction=-1, segments=64, rings=16):
    """Spherical cap with base circle of `radius` at `center`, bulging `height` along Z*direction."""
    sphere_r = (radius ** 2 + height ** 2) / (2 * height)
    bm = bmesh.new()
    base = []
    rings_v = []
    for j in range(rings + 1):
        t = j / rings
        z = height * t
        rr = math.sqrt(max(sphere_r ** 2 - (sphere_r - height + z) ** 2, 0.0))
        ring = []
        if j == rings:
            ring = [bm.verts.new((0, 0, z * direction))]
        else:
            for i in range(segments):
                a = 2 * math.pi * i / segments
                ring.append(bm.verts.new((rr * math.cos(a), rr * math.sin(a), z * direction)))
        rings_v.append(ring)
    for j in range(rings):
        a, b = rings_v[j], rings_v[j + 1]
        for i in range(segments):
            if len(b) == 1:
                bm.faces.new((a[i], a[(i + 1) % segments], b[0]))
            else:
                bm.faces.new((a[i], a[(i + 1) % segments], b[(i + 1) % segments], b[i]))
    bm.faces.new(list(reversed(rings_v[0])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = center
    smooth(obj)
    return obj


def bevel(obj, width, segments=3, angle=35):
    mod = obj.modifiers.new("Bevel", 'BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    mod.angle_limit = math.radians(angle)
    mod.harden_normals = False
    return mod


def smooth(obj, angle=35):
    mesh = obj.data
    for p in mesh.polygons:
        p.use_smooth = True
    # auto-smooth equivalent in Blender 4.1+: smooth by angle modifier via geometry nodes asset
    # is not available headless, so split sharp edges instead.
    mod = obj.modifiers.get("EdgeSplit") or obj.modifiers.new("EdgeSplit", 'EDGE_SPLIT')
    mod.split_angle = math.radians(angle)
    mod.use_edge_sharp = False
    return obj


def boolean(target, cutter, op='DIFFERENCE', apply=True, keep_cutter=False):
    mod = target.modifiers.new("Bool_" + cutter.name, 'BOOLEAN')
    mod.operation = op
    mod.object = cutter
    mod.solver = 'EXACT'
    # booleans must run before bevel / edge split
    idx = target.modifiers.find(mod.name)
    if idx > 0:
        target.modifiers.move(idx, 0)
    if apply:
        apply_modifier(target, mod.name)
    if not keep_cutter:
        bpy.data.objects.remove(cutter, do_unlink=True)
    else:
        cutter.hide_render = True
        cutter.hide_viewport = True
    return target


def apply_modifier(obj, name):
    bpy.context.view_layer.objects.active = obj
    with bpy.context.temp_override(object=obj, active_object=obj, selected_objects=[obj]):
        bpy.ops.object.modifier_apply(modifier=name)


def text_mesh(name, body, size, center, rot=(math.radians(90), 0, 0), depth=0.0,
              align='CENTER', font_path=None):
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.extrude = depth
    cu.align_x = align
    cu.align_y = 'CENTER'
    if font_path and os.path.exists(font_path):
        cu.font = bpy.data.fonts.load(font_path)
    obj = bpy.data.objects.new(name, cu)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = center
    obj.rotation_euler = rot
    # convert to mesh so it exports to glTF
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(obj.evaluated_get(deps))
    mobj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(mobj)
    mobj.matrix_world = obj.matrix_world.copy()
    bpy.data.objects.remove(obj, do_unlink=True)
    return mobj


def parent_all(root_name, objs):
    root = bpy.data.objects.new(root_name, None)
    root.empty_display_type = 'PLAIN_AXES'
    root.empty_display_size = 0.02
    objs[0].users_collection[0].objects.link(root)
    for o in objs:
        o.parent = root
    return root


# --------------------------------------------------------------------------- render + export

def studio(mount='wall', wall_color='#CFCBC4', size_hint=0.12):
    """Neutral product studio. Adds a wall (or ceiling) backdrop at the mounting surface."""
    scene = bpy.context.scene
    world = bpy.data.worlds.new("Studio") if not scene.world else scene.world
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = (0.9, 0.9, 0.9, 1)
    bg.inputs["Strength"].default_value = 0.35

    studio_col = collection("Studio")
    wall_mat = material("Studio wall", srgb(wall_color), roughness=0.9)
    span = size_hint * 12
    if mount == 'wall':
        wall = rounded_box("Backdrop wall", span, span, 0.01, center=(0, 0.005, 0))
    else:
        wall = rounded_box("Backdrop ceiling", span, span, 0.01, axis='Z', center=(0, 0, 0.005))
    link(assign(wall, wall_mat), studio_col)

    def area(name, loc, target, power, size, color=(1, 1, 1)):
        ld = bpy.data.lights.new(name, 'AREA')
        ld.energy = power
        ld.size = size
        ld.color = color
        lo = bpy.data.objects.new(name, ld)
        studio_col.objects.link(lo)
        lo.location = loc
        direction = Vector(target) - Vector(loc)
        lo.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        return lo

    s = size_hint
    if mount == 'wall':
        area("Key", (-4 * s, -6 * s, 4 * s), (0, 0, 0), 60 * s / 0.12, 3 * s, (1.0, 0.97, 0.93))
        area("Fill", (5 * s, -6 * s, 0.5 * s), (0, 0, 0), 22 * s / 0.12, 4 * s, (0.93, 0.96, 1.0))
        area("Top", (0, -2 * s, 7 * s), (0, 0, 0), 25 * s / 0.12, 3 * s)
    else:
        area("Key", (-4 * s, -4 * s, -6 * s), (0, 0, 0), 60 * s / 0.12, 3 * s, (1.0, 0.97, 0.93))
        area("Fill", (5 * s, 3 * s, -5 * s), (0, 0, 0), 22 * s / 0.12, 4 * s, (0.93, 0.96, 1.0))
        area("Rim", (0, 7 * s, -2 * s), (0, 0, 0), 25 * s / 0.12, 3 * s)
    return studio_col


def camera(name, loc, target, lens=85, ortho_scale=None):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.clip_start = 0.001
    if ortho_scale:
        cd.type = 'ORTHO'
        cd.ortho_scale = ortho_scale
    co = bpy.data.objects.new(name, cd)
    collection("Studio").objects.link(co)
    co.location = loc
    co.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return co


def render(path, cam, res=1600, samples=128, exposure=-0.9):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    except TypeError:
        pass
    scene.render.resolution_x = res
    scene.render.resolution_y = res
    scene.render.film_transparent = False
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = exposure
    scene.render.image_settings.file_format = 'PNG'
    scene.camera = cam
    scene.render.filepath = path
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.render.render(write_still=True)


def export(blend_path, glb_path, product_collections):
    os.makedirs(os.path.dirname(blend_path), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=blend_path, compress=True)
    # GLB: product only (no studio), all modifiers applied
    studio_col = bpy.data.collections.get("Studio")
    if studio_col:
        bpy.context.view_layer.layer_collection.children["Studio"].exclude = True
    bpy.ops.export_scene.gltf(filepath=glb_path, export_format='GLB', use_active_collection=False,
                              use_visible=True, export_apply=True, export_yup=True)
    if studio_col:
        bpy.context.view_layer.layer_collection.children["Studio"].exclude = False


def dims_report(objs):
    deps = bpy.context.evaluated_depsgraph_get()
    mn = Vector((1e9,) * 3)
    mx = Vector((-1e9,) * 3)
    for o in objs:
        if o.type != 'MESH':
            continue
        ev = o.evaluated_get(deps)
        for v in ev.data.vertices:
            w = ev.matrix_world @ v.co
            mn = Vector(map(min, mn, w))
            mx = Vector(map(max, mx, w))
    size = (mx - mn) * 1000
    return {"min_mm": [round(c * 1000, 2) for c in mn], "max_mm": [round(c * 1000, 2) for c in mx],
            "size_mm": [round(c, 2) for c in size]}


def brushed_metal(name, hexcolor, roughness=0.32, direction='Z', scale=5000.0, strength=0.07):
    """Brushed metal: metallic base with fine streaks running along `direction` (object space)."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    base = srgb(hexcolor)
    bsdf.inputs["Metallic"].default_value = 1.0
    coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    sx = sy = sz = scale
    if direction == 'Z':
        sz = 2.0
    elif direction == 'X':
        sx = 2.0
    else:
        sy = 2.0
    mapping.inputs["Scale"].default_value = (sx, sy, sz)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 1.0
    noise.inputs["Detail"].default_value = 6.0
    nt.links.new(coord.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], noise.inputs["Vector"])
    ramp_c = nt.nodes.new("ShaderNodeValToRGB")
    ramp_c.color_ramp.elements[0].color = (*[c * (1 - strength) for c in base], 1)
    ramp_c.color_ramp.elements[1].color = (*[min(1.0, c * (1 + strength)) for c in base], 1)
    nt.links.new(noise.outputs["Fac"], ramp_c.inputs["Fac"])
    nt.links.new(ramp_c.outputs["Color"], bsdf.inputs["Base Color"])
    ramp_r = nt.nodes.new("ShaderNodeMapRange")
    ramp_r.inputs["To Min"].default_value = roughness * 0.8
    ramp_r.inputs["To Max"].default_value = roughness * 1.25
    nt.links.new(noise.outputs["Fac"], ramp_r.inputs["Value"])
    nt.links.new(ramp_r.outputs["Result"], bsdf.inputs["Roughness"])
    bsdf.inputs["Anisotropic"].default_value = 0.6
    mat.diffuse_color = (*base, 1.0)
    return mat


def chevron(name, width, height, stroke, center, up=True, depth=0.05 * MM):
    """Chevron mark (^ if up else v) lying on a wall-facing (-Y) surface, centred at `center`."""
    half, hh = width / 2, height / 2
    s = 1 if up else -1  # +1: tip at top
    # outline in the XZ plane (x, z), tip at (0, s*hh)
    ti = stroke * 1.4  # vertical thickness at the tip
    outline = [(-half, -s * hh), (0, s * hh), (half, -s * hh),
               (half - stroke, -s * hh), (0, s * hh - s * ti), (-half + stroke, -s * hh)]
    bm = bmesh.new()
    fr = [bm.verts.new((x, -depth / 2, z)) for x, z in outline]
    bk = [bm.verts.new((x, depth / 2, z)) for x, z in outline]
    bm.faces.new(fr)
    bm.faces.new(list(reversed(bk)))
    n = len(outline)
    for i in range(n):
        bm.faces.new((fr[i], bk[i], bk[(i + 1) % n], fr[(i + 1) % n]))
    bmesh.ops.triangulate(bm, faces=bm.faces[:2])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    obj = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(obj)
    obj.location = center
    return obj


def image_material(name, image_path, emission_strength=0.0, roughness=0.2, coat=0.0):
    """Material using an image as base colour (and emission, for lit screens)."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = bpy.data.images.load(image_path)
    tex.extension = 'CLIP'
    nt.links.new(tex.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    if coat:
        bsdf.inputs["Coat Weight"].default_value = coat
    if emission_strength:
        nt.links.new(tex.outputs["Color"], bsdf.inputs["Emission Color"])
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def planar_uv(obj, axis='Y'):
    """Project UVs flat onto the face plane (0-1 over the object's bounding box)."""
    me = obj.data
    if not me.uv_layers:
        me.uv_layers.new()
    uv = me.uv_layers.active.data
    xs = [v.co.x for v in me.vertices]
    ys = [v.co.y for v in me.vertices]
    zs = [v.co.z for v in me.vertices]
    for poly in me.polygons:
        for li in poly.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            if axis == 'Y':
                u = (co.x - min(xs)) / (max(xs) - min(xs))
                v = (co.z - min(zs)) / (max(zs) - min(zs))
            else:
                u = (co.x - min(xs)) / (max(xs) - min(xs))
                v = (co.y - min(ys)) / (max(ys) - min(ys))
            uv[li].uv = (u, v)


def perforated(name, hexcolor, scale=900.0, roughness=0.55):
    """Fine perforated-metal grille: dark dots via a dot pattern on a flat colour."""
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    coord = nt.nodes.new("ShaderNodeTexCoord")
    vor = nt.nodes.new("ShaderNodeTexVoronoi")
    vor.feature = 'F1'
    vor.inputs["Scale"].default_value = scale
    vor.inputs["Randomness"].default_value = 0.0
    nt.links.new(coord.outputs["Object"], vor.inputs["Vector"])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].position = 0.18
    ramp.color_ramp.elements[0].color = (0.05, 0.05, 0.05, 1)
    ramp.color_ramp.elements[1].position = 0.24
    ramp.color_ramp.elements[1].color = (*srgb(hexcolor), 1)
    nt.links.new(vor.outputs["Distance"], ramp.inputs["Fac"])
    nt.links.new(ramp.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = roughness
    mat.diffuse_color = (*srgb(hexcolor), 1.0)
    return mat


def finish(slug, category, vis, hid, objs, hidden, root_name, mount='wall', variant=None,
           no_render=True, samples=128, size_hint=0.13, front=None, tq=None):
    """Parent, report, optionally render, and export a product."""
    out = os.path.join(os.path.dirname(__file__), "..", category, slug)
    root = parent_all(root_name, objs + hidden)
    link(root, vis)
    print("DIMS visible:", dims_report(objs))
    name = slug + (f"_{variant}" if variant else "")
    if not no_render:
        studio(mount, size_hint=size_hint)
        s = size_hint / 0.13
        if mount == 'wall':
            fc = camera("Cam front", (0, -0.62 * s, 0), (0, 0, 0), lens=135)
            tc = camera("Cam three-quarter", (-0.30 * s, -0.50 * s, 0.14 * s), (0, -0.004, 0), lens=135)
        else:
            fc = camera("Cam front", (0, 0, -0.62 * s), (0, 0, 0), lens=135)
            tc = camera("Cam three-quarter", (-0.30 * s, -0.40 * s, -0.36 * s), (0, 0, -0.004), lens=135)
        # PRODUCT_RENDER_VIEWS=front|three-quarter (default both), PRODUCT_RENDER_RES (default 1600)
        views = os.environ.get("PRODUCT_RENDER_VIEWS", "front,three-quarter").split(",")
        res = int(os.environ.get("PRODUCT_RENDER_RES", 1600))
        for view, cam_obj in (("front", fc), ("three-quarter", tc)):
            if view in views:
                render(os.path.join(out, "renders", f"{name}_{view}.png"), cam_obj, res=res, samples=samples)
    export(os.path.join(out, f"{name}.blend"), os.path.join(out, f"{name}.glb"), [vis, hid])
    print("SAVED", name)
    return root
