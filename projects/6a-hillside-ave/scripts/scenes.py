"""Room scenes for the 6A Hillside Avenue FF&E schedule (Q7091 Rev A).

Each scene: an AI-generated backplate (Higgsfield, GPT Image 2.6, from the client's render of the house)
and the product models from models/ placed at measured positions.

Scale for wall scenes comes from the 2.4 m door (2.1 m for the gate) in each plate: ppm = door height in
pixels / door height. With the camera level and its horizon at the image centre, the wall sits at
D = f_px / ppm. Ceiling scenes use a 75 degree horizontal field of view (solved from the study-corner
plate, see solve_corner.py) and the 2.6 m ceiling from the RCPs (FCL 2600 AFFL).
"""
import math
import os

PLATES = os.path.join(os.path.dirname(__file__), "..", "plates")
LAYERS = os.path.join(os.path.dirname(__file__), "..", "layers")
M = "models/"
KP = M + "lighting/control4-contemporary-wired-keypad/control4-contemporary-wired-keypad_1-1-3-U_SW-SW.blend"
TS = M + "touchscreens-intercom/control4-t5-8in-in-wall/control4-t5-8in-in-wall_WH.blend"
SP = M + "audio-visual/dali-phantom-e-ceiling/dali-phantom-e-ceiling_e-80.blend"
OD = M + "audio-visual/triad-od26/triad-od26_white.blend"
CM = M + "network-cameras/luma-turret-camera/luma-turret-camera_white.blend"
DB = M + "touchscreens-intercom/control4-chime-video-doorbell/control4-chime-video-doorbell_BL.blend"
RD = M + "security/inner-range-sifer-keypad/inner-range-sifer-keypad.blend"
EX = M + "security/inner-range-elitex-keypad/inner-range-elitex-keypad.blend"
XB = M + "security/x2-exit-button/x2-exit-button.blend"
BO = M + "security/bosch-blue-line-gen2/bosch-blue-line-gen2.blend"
ZP = M + "lighting/zencontrol-dali2-pir-5m/zencontrol-dali2-pir-5m.blend"
AP = M + "network-cameras/araknis-an-520-ap-i/araknis-an-520-ap-i.blend"
OX = M + "lighting/optex-ap-360b/optex-ap-360b.blend"


def fpx(w, hfov):
    return (w / 2) / math.tan(math.radians(hfov) / 2)


def wall_scene(plate, size, ppm, floor_v, products, hfov=65, **kw):
    w, h = size
    D = fpx(w, hfov) / ppm
    cam_h = (floor_v - h / 2) / ppm
    for p in products:
        p.setdefault("plane", ("y", D))
    s = dict(plate=plate, size=size, hfov=hfov, cam_h=cam_h, products=products,
             catchers=[("y", D, (0, cam_h), 12)], out_dir=LAYERS, wall_D=D, ppm=ppm, floor_v=floor_v)
    s.update(kw)
    return s


INTERIOR_WORLD = dict(world_color="#EDE6DB", world_strength=0.9)

SCENES = {
    # 01 Lighting keypad: entry hall, beside the 2.4 m oak door, 1000 AFFL, 200 mm off the door
    "01-keypad": wall_scene("p1.jpg", (2688, 1520), ppm=504, floor_v=1319,
                            products=[dict(blend=KP, pixel=(1060 + 0.2 * 504, 1319 - 1.0 * 504))],
                            lights=[dict(name="Key", loc=(4, 1.0, 2.6), target=(0.3, 4.2, 1.0), energy=900, size=3)],
                            **INTERIOR_WORLD),
    # 02 Touchscreen: kitchen, left of the pantry door, 1400 AFFL (RCP legend)
    "02-touchscreen": wall_scene("p2.jpg", (2688, 1520), ppm=425, floor_v=1237,
                                 products=[dict(blend=TS, pixel=(946 - 0.45 * 425, 1237 - 1.4 * 425))],
                                 lights=[dict(name="Key", loc=(-4, 1.0, 2.4), target=(-1.3, 5.0, 1.4), energy=900, size=3)],
                                 calib=dict(offset=(-0.4, 0, 0)),
                                 **INTERIOR_WORLD),
    # 04 Outdoor speakers: terrace, pair high on the sandstone wall under the soffit
    "04-outdoor": wall_scene("p4.jpg", (2688, 1520), ppm=298, floor_v=760 + 1.5 * 298,
                             products=[dict(blend=OD, pixel=(700, 470)), dict(blend=OD, pixel=(1960, 470))],
                             lights=[dict(name="Bounce", loc=(1, 2.0, 0.2), target=(0.5, 7, 2.4), energy=1400, size=6),
                                     dict(name="Side", loc=(8, 3, 1.6), target=(0, 7, 2.4), energy=900, size=4)],
                             world_color="#E9E4DA", world_strength=0.8, calib=dict(albedo=0.55)),
    # 06 Video doorbell: front entry pier, right of the pivot door, centre 1450 AFFL
    "06-doorbell": wall_scene("p6.jpg", (2688, 1520), ppm=389, floor_v=1284,
                              products=[dict(blend=DB, pixel=(1109 + 0.3 * 389, 1284 - 1.45 * 389))],
                              lights=[dict(name="Sun", type="SUN", loc=(-3, 0, 6), target=(1, 5.4, 1.4), energy=3.0, angle=2)],
                              world_color="#DCE4EE", world_strength=0.7),
    # 07a Keypad reader: street gate pier, latch side, centre 1150 AFFL
    "07a-reader": wall_scene("p7.jpg", (2048, 1360), ppm=396, floor_v=1145,
                             products=[dict(blend=RD, pixel=(976 + 0.18 * 396, 1145 - 1.15 * 396))],
                             lights=[dict(name="Sun", type="SUN", loc=(-3, 0, 6), target=(0.5, 4, 1.2), energy=3.0, angle=2)],
                             world_color="#DCE4EE", world_strength=0.7),
    # 07b Alarm keypad (1500 AFFL) above the exit button (1100 AFFL) on the laundry cupboard; scale from the
    # 900 mm laundry bench and floor-to-ceiling joinery (p11)
    "07b-alarm": wall_scene("p11.jpg", (2688, 1520), ppm=510, floor_v=1396,
                            products=[dict(blend=EX, pixel=(820, 1396 - 1.5 * 510)),
                                      dict(blend=XB, pixel=(820, 1396 - 1.1 * 510))],
                            lights=[dict(name="Window", loc=(4.0, 1.0, 1.8), target=(-0.5, 4.5, 1.3), energy=700, size=3)],
                            **INTERIOR_WORLD),
    # 03 In-ceiling speakers: formal living, stereo pair of E-80 round grilles
    "03-speakers": dict(plate="p3.jpg", size=(2688, 1520), hfov=75, cam_h=1.37, out_dir=LAYERS,
                        products=[dict(blend=SP, pos=(-1.45, 4.6, 2.6)), dict(blend=SP, pos=(1.45, 4.6, 2.6))],
                        catchers=[("z", 2.6, (0, 5), 14)],
                        lights=[dict(name="Window", loc=(0, 8.5, 1.2), target=(0, 4, 2.6), energy=2500, size=6)],
                        **INTERIOR_WORLD),
    # 05 Turret camera: terrace soffit, looking up
    "05-camera": dict(plate="p5.jpg", size=(2688, 1520), hfov=75, cam_h=1.6, pitch=35, out_dir=LAYERS,
                      products=[dict(blend=CM, pixel=(1640, 470), plane=("z", 3.0), rot=(0, 0, -30))],
                      catchers=[("z", 3.0, (0, 3), 12)],
                      lights=[dict(name="Ground bounce", loc=(0, 1.5, 0.0), target=(0.5, 2.5, 3.0), energy=1500, size=5),
                              dict(name="Garden", loc=(-6, 2, 1.0), target=(0.5, 2.5, 3.0), energy=1500, size=5)],
                      world_color="#E6E8EA", world_strength=0.8),
    # 08a Bosch Blue Line: tucked into the study's wall/ceiling corner (corner at x 2.0, y 2.393; flat back
    # across the corner, so its back edges touch both walls; top against the ceiling)
    "08a-bosch": dict(plate="p9.jpg", size=(2688, 1520), hfov=75.0, cam_h=1.7, pitch=16.8, yaw=38.0, out_dir=LAYERS,
                      products=[dict(blend=BO, pos=(2.0 - 0.0216, 2.393 - 0.0216, 2.6 - 0.0525 - 0.002), rot=(0, 0, -45))],
                      catchers=[("y", 2.393, (0, 1.7), 8), ("x", 2.0, (1.0, 1.7), 8), ("z", 2.6, (0, 0), 10)],
                      calib=dict(offset=(-0.5, 0.0216, -0.1), axis="y"),
                      lights=[dict(name="Window", loc=(3.2, 0.5, 1.4), target=(1.6, 2.0, 2.4), energy=900, size=3)],
                      **INTERIOR_WORLD),
    # 08b Optex AP-360B: recessed in the middle of the master bedroom ceiling (p10)
    "08b-optex": dict(plate="p10.jpg", size=(2688, 1520), hfov=75, cam_h=1.89, out_dir=LAYERS,
                      products=[dict(blend=OX, pos=(0.0, 2.3, 2.6))],
                      catchers=[("z", 2.6, (0, 4), 12)],
                      calib=dict(offset=(0.35, 0, 0)),
                      lights=[dict(name="Window", loc=(0, 7.5, 1.0), target=(0, 3, 2.6), energy=2000, size=5)],
                      **INTERIOR_WORLD),
    # 09 Wi-Fi access point: ceiling mounted (always), on the underside of the top of the study's open joinery
    # cupboard (p12), centred in the upper compartment. Geometry from the plate (hfov 65, f = 2110 px): back
    # panel at y 4.64 (ppm 455, its floor line at v 1320 gives cam_h 1.23), front edge at y 4.14; the underside
    # of the cupboard top is 525 px above the horizon at the back panel, so z = 1.23 + 1.16 = 2.39.
    "09-access-point": dict(plate="p12.jpg", size=(2688, 1520), hfov=65, cam_h=1.23, out_dir=LAYERS,
                            products=[dict(blend=AP, pos=(0.03, 4.39, 2.39))],
                            catchers=[("z", 2.39, (0.03, 4.39), 0.9), ("y", 4.64, (0.03, 1.9), 1.1)],
                            calib=dict(offset=(0.3, 0.25, -0.5), axis="y"),
                            lights=[dict(name="Room", loc=(-2.5, 0.5, 1.0), target=(0.0, 4.4, 2.3), energy=500, size=3)],
                            world_color="#E9E1D4", world_strength=0.6),
}
