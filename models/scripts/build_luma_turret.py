"""Luma 820 / 520 series turret IP camera (LUM-820-IP-TFW, LUM-520-IP-TFW), ceiling/soffit mount.

Sources: spec-sheets/network-cameras/luma-820-turret-LUM-820-IP-TF_cutsheet.pdf (94.6 x 82.8 mm),
         luma-520-turret-LUM-520-IP-TF_cutsheet.pdf
  * Base ring 94.6 mm diameter, 82.8 mm overall height; eyeball with lens + IR window
  * Shown aimed 35 degrees below horizontal. Ceiling at Z = 0, hangs -Z.

Usage: python build_luma_turret.py [--finish white|black] [--render]
"""
DEFAULT_FINISH = "white"
import argparse
import math
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from common import *  # noqa

ap = argparse.ArgumentParser()
ap.add_argument("--finish", default=DEFAULT_FINISH)
ap.add_argument("--render", action="store_true", help="also render studio images (default: model only)")
ap.add_argument("--samples", type=int, default=128)
args = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
reset_scene()
hexc = {"white": "#F2F2F0", "black": "#1D1D1E"}[args.finish]
vis = collection("Luma turret")
hid = collection("Luma turret - concealed")
shell = material(f"Luma shell ({args.finish})", srgb(hexc), roughness=0.35)
blk = material("Lens bezel (black gloss)", srgb("#0B0B0C"), roughness=0.08, coat=1.0)
lensm = material("Lens glass", srgb("#101418"), roughness=0.02, coat=1.0)
R = 94.6 / 2 * MM
base = cylinder("Base ring", R, 12 * MM, center=(0, 0, -6 * MM), edge_bevel=2.5 * MM, bevel_segments=4)
link(assign(base, shell), vis)
skirt = cylinder("Trim skirt", R - 3 * MM, 22 * MM, center=(0, 0, -23 * MM), edge_bevel=3 * MM, bevel_segments=4)
link(assign(skirt, shell), vis)
ball_r = 35 * MM
ball = dome("Eyeball", ball_r, 2 * ball_r * 0.999, center=(0, 0, -34 * MM + ball_r), direction=-1, segments=96, rings=40)
ball.location.z = -12 * MM - 0.2 * MM
link(assign(ball, shell), vis)
# lens face: tilted 35 deg towards -Y
pitch = math.radians(35)
cx, cz = 0, -12 * MM - ball_r
dirv = Vector((0, -math.cos(pitch), -math.sin(pitch)))
face_c = Vector((cx, 0, cz)) + dirv * (ball_r + 0.8 * MM)
bez = cylinder("Lens bezel", 21 * MM, 9 * MM, center=face_c, verts=64, edge_bevel=1.5 * MM)
bez.rotation_euler = dirv.to_track_quat('Z', 'Y').to_euler()
link(assign(bez, blk), vis)
ln = cylinder("Lens", 7 * MM, 2 * MM, center=face_c + dirv * 4.6 * MM, verts=48)
ln.rotation_euler = bez.rotation_euler
link(assign(ln, lensm), vis)
finish("luma-turret-camera", "network-cameras", vis, hid, [base, skirt, ball, bez, ln], [], "Luma turret",
       mount='ceiling', variant=args.finish, no_render=not args.render, samples=args.samples, size_hint=0.2)
