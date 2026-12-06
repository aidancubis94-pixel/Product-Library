"""Quick studio render of one view of a built product, for document pictures.

Usage: python render_views.py <product.blend> <front|three-quarter> [--res 1000] [--samples 48]
Writes renders/<name>_<view>.png next to the blend, using the blend's own studio camera.
"""
import argparse
import os
import sys

import bpy

ap = argparse.ArgumentParser()
ap.add_argument("blend")
ap.add_argument("view")
ap.add_argument("--res", type=int, default=1000)
ap.add_argument("--samples", type=int, default=48)
a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a.blend))
sc = bpy.context.scene
sc.camera = bpy.data.objects["Cam " + a.view]
sc.render.resolution_x = sc.render.resolution_y = a.res
sc.cycles.samples = a.samples
sc.cycles.use_denoising = True
name = os.path.splitext(os.path.basename(a.blend))[0]
out = os.path.join(os.path.dirname(os.path.abspath(a.blend)), "renders", f"{name}_{a.view}.png")
os.makedirs(os.path.dirname(out), exist_ok=True)
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("RENDERED", out)
