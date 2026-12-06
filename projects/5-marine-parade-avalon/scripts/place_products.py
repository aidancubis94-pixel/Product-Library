"""Render product models from the Blender library into a room backplate.

The backplate is a photo/AI room image. A pinhole camera is matched to it (level or pitched, horizontal
FOV given); the wall or ceiling the product mounts on is a shadow catcher, so the render is the product
plus its contact shadow on a transparent background, at the plate's full resolution, ready to composite.

Usage: python place_products.py -- <scene-name>   (scenes defined in scenes.py)
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(REPO, "models", "scripts"))
sys.path.insert(0, HERE)
from common import *  # noqa
from mathutils import Euler, Matrix
from bpy_extras.object_utils import world_to_camera_view
from scenes import SCENES

name = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else sys.argv[1]
S = SCENES[name]
reset_scene()
scene = bpy.context.scene
W, H = S["size"]

# ---- camera: at (0, 0, cam_h), looking along +Y, pitched up by `pitch`, yawed by `yaw` (deg)
cd = bpy.data.cameras.new("Plate camera")
cd.sensor_fit = 'HORIZONTAL'
cd.sensor_width = 36
f_px = (W / 2) / math.tan(math.radians(S["hfov"]) / 2)
cd.lens = f_px / W * 36
cd.clip_start = 0.01
cd.clip_end = 100
cd.shift_x = S.get("shift", (0, 0))[0]
cd.shift_y = S.get("shift", (0, 0))[1]
cam = bpy.data.objects.new("Plate camera", cd)
scene.collection.objects.link(cam)
cam.location = (0, 0, S["cam_h"])
cam.rotation_euler = Euler((math.radians(90 + S.get("pitch", 0)), 0, math.radians(-S.get("yaw", 0))), 'XYZ')
scene.camera = cam
bpy.context.view_layer.update()


def pixel_ray(u, v):
    """World-space ray through plate pixel (u, v) (origin top-left)."""
    x = (u - W / 2) / f_px
    y = -(v - H / 2) / f_px
    d = cam.matrix_world.to_3x3() @ Vector((x, y, -1)).normalized()
    return cam.matrix_world.translation.copy(), d


def on_plane(u, v, axis, value):
    o, d = pixel_ray(u, v)
    i = "xyz".index(axis)
    t = (value - o[i]) / d[i]
    return o + d * t


def append_product(blend, root_hint=None):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.collections = [c for c in src.collections if "concealed" not in c and c != "Studio"]
    objs = []
    for c in dst.collections:
        for o in c.all_objects:
            if o.name not in scene.collection.all_objects:
                scene.collection.objects.link(o)
            objs.append(o)
    roots = [o for o in objs if o.parent is None]
    return roots, objs


col_mat = material("catcher", (0.8, 0.8, 0.8), roughness=0.9)
for spec in S["catchers"]:
    axis, value, center, size = spec
    if axis == 'y':
        p = rounded_box("catcher", size, size, 0.002, center=(center[0], value + 0.001, center[1]))
    elif axis == 'z':
        p = rounded_box("catcher", size, size, 0.002, axis='Z', center=(center[0], center[1], value + 0.001))
    else:  # x-wall
        p = rounded_box("catcher", 0.002, size, size, axis='Y', center=(value, center[0], center[1]))
        p.rotation_euler = (0, 0, 0)
        p.scale = (1, 1, 1)
    p.is_shadow_catcher = True
    assign(p, col_mat)

all_objs = []
for prod in S["products"]:
    roots, objs = append_product(os.path.join(REPO, prod["blend"]))
    all_objs += objs
    if "pixel" in prod:
        pos = on_plane(*prod["pixel"], prod["plane"][0], prod["plane"][1])
    else:
        pos = Vector(prod["pos"])
    if "offset" in prod:
        pos += Vector(prod["offset"])
    rot = Euler([math.radians(a) for a in prod.get("rot", (0, 0, 0))], 'XYZ')
    for r in roots:
        r.matrix_world = Matrix.Translation(pos) @ rot.to_matrix().to_4x4() @ r.matrix_world
    print("PLACED", prod["blend"], tuple(round(c, 3) for c in pos))

# ---- lighting: uniform world (bounce from the room) + key area light from the plate's light direction
world = bpy.data.worlds.new("Room")
scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (*srgb(S.get("world_color", "#E8E2D8")), 1)
bg.inputs["Strength"].default_value = S.get("world_strength", 0.8)
for k in S.get("lights", []):
    ld = bpy.data.lights.new(k["name"], 'AREA' if k.get("type", "AREA") == "AREA" else 'SUN')
    ld.energy = k["energy"]
    if ld.type == 'AREA':
        ld.size = k.get("size", 2.0)
    else:
        ld.angle = math.radians(k.get("angle", 3))
    ld.color = srgb(k.get("color", "#FFF6EA"))
    lo = bpy.data.objects.new(k["name"], ld)
    scene.collection.objects.link(lo)
    tgt = Vector(k.get("target", (0, 4, 1.5)))
    lo.location = k["loc"]
    lo.rotation_euler = (tgt - Vector(k["loc"])).to_track_quat('-Z', 'Y').to_euler()

# ---- exposure calibration: a matte patch (albedo of the mounting surface) beside the product is rendered
# first, and the exposure is set so it matches the plate's brightness at that spot.
import numpy as np


def srgb_to_lin(c):
    c = np.asarray(c, dtype=float)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


cal = S.get("calib", {})
albedo = cal.get("albedo", 0.8)
first = S["products"][0]
anchor = on_plane(*first["pixel"], *first["plane"]) if "pixel" in first else Vector(first["pos"])
anchor = anchor + Vector(cal.get("offset", (0.35, 0, 0)))
axis = first.get("plane", ("z",))[0] if "pixel" in first else ("z" if abs(anchor.z - 2.6) < 0.05 or "ceiling" in cal else "y")
axis = cal.get("axis", axis)
psz = cal.get("size", 0.18)
if axis == "y":
    patch = rounded_box("calib patch", psz, psz, 0.002, center=(anchor.x, anchor.y - 0.003, anchor.z))
else:
    patch = rounded_box("calib patch", psz, psz, 0.002, axis='Z', center=(anchor.x, anchor.y, anchor.z - 0.003))
assign(patch, material("calib", (albedo, albedo, albedo), roughness=1.0, specular=0.2))
bpy.context.view_layer.update()
pc = world_to_camera_view(scene, cam, patch.matrix_world.translation)
pu, pv = pc.x * W, (1 - pc.y) * H
plate_img = bpy.data.images.load(os.path.join(HERE, "..", "plates", S["plate"]))
px = np.array(plate_img.pixels[:]).reshape(plate_img.size[1], plate_img.size[0], plate_img.channels)[::-1]
rpx = max(int(psz * 0.25 * f_px / (patch.matrix_world.translation - cam.location).length), 2)
win = px[int(pv) - rpx:int(pv) + rpx, int(pu) - rpx:int(pu) + rpx, :3]
# Image.pixels returns the stored (sRGB-encoded) values of an 8-bit PNG: linearise to compare with the render
target = srgb_to_lin(win.reshape(-1, 3)).mean(0)

r = scene.render
r.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.use_denoising = True
r.resolution_x, r.resolution_y = W, H
r.resolution_percentage = 100
r.film_transparent = True
r.use_border = True
r.use_crop_to_border = False
scene.view_settings.view_transform = 'Standard'
scene.view_settings.look = 'None'
r.image_settings.file_format = 'OPEN_EXR'
r.image_settings.color_depth = '32'
m = 0.01
r.border_min_x, r.border_max_x = pc.x - m, pc.x + m
r.border_min_y, r.border_max_y = pc.y - m * W / H, pc.y + m * W / H
scene.cycles.samples = 32
scene.view_settings.exposure = 0.0
calib_path = os.path.join(S["out_dir"], f"{name}_calib.exr")
r.filepath = calib_path
bpy.ops.render.render(write_still=True)
ci = bpy.data.images.load(calib_path)
cp = np.array(ci.pixels[:]).reshape(ci.size[1], ci.size[0], 4)[::-1]
cw = cp[int(pv) - 2:int(pv) + 2, int(pu) - 2:int(pu) + 2]
got = cw[..., :3].reshape(-1, 3).mean(0)
lum = lambda c: 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]
exposure = math.log2(max(lum(target), 1e-4) / max(lum(got), 1e-4)) + S.get("exposure_bias", 0.0)
print("CALIB plate", np.round(target, 3), "render", np.round(got, 3), "exposure", round(exposure, 2), "at", int(pu), int(pv))
bpy.data.objects.remove(patch, do_unlink=True)

# ---- final render: only the region around the products, at `scale` x the plate resolution so the
# products stay sharp when the composite is cropped in on them (composite.py upscales the plate to match)
k = S.get("scale", 2)
r.resolution_x, r.resolution_y = W * k, H * k
bpy.context.view_layer.update()
deps = bpy.context.evaluated_depsgraph_get()
xs, ys = [], []
for o in all_objs:
    if o.type != 'MESH':
        continue
    ev = o.evaluated_get(deps)
    for corner in ev.bound_box:
        p = world_to_camera_view(scene, cam, ev.matrix_world @ Vector(corner))
        xs.append(p.x); ys.append(p.y)
pad = 0.04
r.border_min_x, r.border_max_x = max(min(xs) - pad, 0), min(max(xs) + pad, 1)
r.border_min_y, r.border_max_y = max(min(ys) - pad, 0), min(max(ys) + pad, 1)
scene.cycles.samples = S.get("samples", 96)
scene.view_settings.exposure = exposure
r.image_settings.file_format = 'PNG'
r.image_settings.color_mode = 'RGBA'
r.image_settings.color_depth = '8'
out = os.path.join(S["out_dir"], f"{name}_layer.png")
r.filepath = out
bpy.ops.render.render(write_still=True)
print("LAYER", out)
for prod_root in [o for o in all_objs if o.parent is None]:
    c = world_to_camera_view(scene, cam, prod_root.matrix_world.translation)
    print("PIXEL", prod_root.name, round(c.x * W), round((1 - c.y) * H))
