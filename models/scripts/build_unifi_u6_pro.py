"""Ubiquiti UniFi U6 Pro access point (U6-Pro), white, ceiling mount.

Source: techspecs.ui.com/unifi/wifi/u6-pro
  * 197 mm diameter x 35 mm; flat white disc with a softly radiused edge, LED ring on the face
Ceiling at Z = 0, faces -Z.

Usage: python build_unifi_u6_pro.py [--render]
"""
DEFAULT_FINISH = "white"
import argparse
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
vis = collection("UniFi U6 Pro")
hid = collection("UniFi U6 Pro - concealed")
R, D = 197 / 2 * MM, 35 * MM
white = material("U6 housing (white)", srgb("#F4F4F2"), roughness=0.3)
body = cylinder("Body", R, D - 3 * MM, center=(0, 0, -(D - 3 * MM) / 2), verts=192, edge_bevel=10 * MM, bevel_segments=8)
link(assign(body, white), vis)
face = dome("Face", R - 12 * MM, 3 * MM, center=(0, 0, -(D - 3 * MM) + 0.3 * MM), direction=-1, segments=192, rings=10)
link(assign(face, white), vis)
ring = cylinder("LED ring", 18 * MM, 0.3 * MM, center=(0, 0, -D - 0.05 * MM), verts=96)
link(assign(ring, material("LED ring (blue)", srgb("#CFE6FF"), emission=(0.25, 0.55, 1.0), emission_strength=4)), vis)
inner = cylinder("LED ring centre", 16.5 * MM, 0.4 * MM, center=(0, 0, -D - 0.1 * MM), verts=96)
link(assign(inner, white), vis)
bracket = cylinder("Mount plate", 70 * MM, 4 * MM, center=(0, 0, 2 * MM))
link(assign(bracket, material("Mount plate (white)", srgb("#E8E8E6"), 0.5)), hid)
finish("unifi-u6-pro", "network-cameras", vis, hid, [body, face, ring, inner], [bracket], "U6-Pro",
       mount='ceiling', no_render=not args.render, samples=args.samples, size_hint=0.3)
