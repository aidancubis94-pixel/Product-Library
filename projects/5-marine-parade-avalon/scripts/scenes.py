"""Room scenes for the 5-7 Marine Parade, Avalon FF&E schedule (Q7106 Rev A).

Backplates: Higgsfield (GPT Image 2.6), styled from the Tovo lighting reference photos on the lighting plans
(reference/). Products: the Blender library in models/, placed with a camera matched to each plate
(place_products.py, copied from the 6A Hillside project).

Wall scenes take their scale from a door in the plate (2.4 m doors, 2.1 m street gate):
ppm = door height in pixels / door height; the camera is level with its horizon at the image centre, so the
wall sits at D = f_px / ppm and the camera height is (floor_v - h/2) / ppm.
Ceiling scenes assume a 75 degree horizontal field of view (as solved for the 6A plates); camera and ceiling
heights come from the plate's own wall/ceiling and wall/floor lines.
"""
import math
import os

LAYERS = os.path.join(os.path.dirname(__file__), "..", "layers")
M = "models/"
KP = M + "lighting/control4-contemporary-wired-keypad/control4-contemporary-wired-keypad_1-1-3-U_SW-SW.blend"
TS = M + "touchscreens-intercom/control4-t5-8in-in-wall/control4-t5-8in-in-wall_WH.blend"
E80 = M + "audio-visual/dali-phantom-e-ceiling/dali-phantom-e-ceiling_e-80.blend"
OD = M + "audio-visual/triad-od26/triad-od26_white.blend"
CM = M + "network-cameras/luma-turret-camera/luma-turret-camera_white.blend"
DS = M + "touchscreens-intercom/control4-ds3-2module-flush/control4-ds3-2module-flush_BL.blend"
RD = M + "security/inner-range-sifer-keypad/inner-range-sifer-keypad.blend"
IN = M + "security/inner-range-inception-7in/inner-range-inception-7in_white.blend"
XB = M + "security/x2-exit-button/x2-exit-button.blend"
BO = M + "security/bosch-blue-line-gen2/bosch-blue-line-gen2.blend"
AP = M + "network-cameras/unifi-u6-pro/unifi-u6-pro.blend"
SIZE = (2688, 1520)


def fpx(w, hfov):
    return (w / 2) / math.tan(math.radians(hfov) / 2)


def wall_scene(plate, ppm, floor_v, products, hfov=65, **kw):
    w, h = SIZE
    D = fpx(w, hfov) / ppm
    cam_h = (floor_v - h / 2) / ppm
    for p in products:
        p.setdefault("plane", ("y", D))
    s = dict(plate=plate, size=SIZE, hfov=hfov, cam_h=cam_h, products=products,
             catchers=[("y", D, (0, cam_h), 12)], out_dir=LAYERS)
    s.update(kw)
    return s


INTERIOR = dict(world_color="#EDE6DB", world_strength=0.9)
DAYLIGHT = dict(world_color="#DCE4EE", world_strength=0.7)
SUN = [dict(name="Sun", type="SUN", loc=(-3, 0, 6), target=(1, 5, 1.4), energy=3.0, angle=2)]

SCENES = {
    # 01 Lighting keypad: entry hall, latch side of the 2.4 m oak door (leaf 260-1366 px), 1000 AFFL,
    # centre 120 mm off the architrave
    "01-keypad": wall_scene("m1.jpg", ppm=461, floor_v=1366,
                            products=[dict(blend=KP, pixel=(864 + 0.12 * 461, 1366 - 1.0 * 461))],
                            lights=[dict(name="Key", loc=(-4, 1.0, 2.4), target=(0.5, 4.0, 1.0), energy=900, size=3)],
                            **INTERIOR),
    # 02 Touchscreen: kitchen, on the wall right of the 2.4 m pantry opening (384-1356 px), 1400 AFFL
    "02-touchscreen": wall_scene("m2.jpg", ppm=405, floor_v=1356,
                                 products=[dict(blend=TS, pixel=(1220, 1356 - 1.4 * 405))],
                                 lights=[dict(name="Key", loc=(4, 1.0, 2.4), target=(0.0, 4.5, 1.4), energy=900, size=3)],
                                 **INTERIOR),
    # 03 In-ceiling speakers: living room, 4.0 surround of E-80s. Ceiling 2.7 m; the back wall's ceiling and
    # floor lines (v 464 / 1140) give a camera height of 1.52 m and the wall at 7.0 m.
    "03-speakers": dict(plate="m3.jpg", size=SIZE, hfov=75, cam_h=1.52, out_dir=LAYERS,
                        products=[dict(blend=E80, pos=(x, y, 2.7)) for y in (3.4, 5.6) for x in (-1.6, 1.6)],
                        catchers=[("z", 2.7, (0, 4.5), 14)],
                        lights=[dict(name="Window", loc=(0, 7.0, 1.4), target=(0, 4, 2.7), energy=2500, size=6)],
                        calib=dict(axis="z"),
                        **INTERIOR),
    # 04 Outdoor speakers: covered terrace, pair high on the sandstone wall either side of the 2.4 m slider
    # (394-1164 px), centres 2.2 m above the deck, below the 2.5 m soffit
    "04-outdoor": wall_scene("m4.jpg", ppm=321, floor_v=1164,
                             products=[dict(blend=OD, pixel=(490, 1164 - 2.2 * 321)),
                                       dict(blend=OD, pixel=(2200, 1164 - 2.2 * 321))],
                             lights=[dict(name="Bounce", loc=(1, 2.0, 0.2), target=(0.5, 6, 2.4), energy=1400, size=6),
                                     dict(name="Side", loc=(-8, 3, 1.6), target=(0, 6, 2.4), energy=900, size=4)],
                             world_color="#E9E4DA", world_strength=0.8, calib=dict(albedo=0.55)),
    # 05 Turret camera: under the eave soffit, about 300 mm off the weatherboard wall, looking up
    "05-camera": dict(plate="m5.jpg", size=SIZE, hfov=75, cam_h=1.6, pitch=35, out_dir=LAYERS,
                      products=[dict(blend=CM, pixel=(1600, 800), plane=("z", 3.0), rot=(0, 0, -20))],
                      catchers=[("z", 3.0, (0, 3), 12)],
                      lights=[dict(name="Ground bounce", loc=(0, 1.5, 0.0), target=(0.5, 2.5, 3.0), energy=1500, size=5),
                              dict(name="Sky", loc=(-6, 2, 1.0), target=(0.5, 2.5, 3.0), energy=1500, size=5)],
                      world_color="#E6E8EA", world_strength=0.8),
    # 06 Gate intercom: flush in the sandstone pier right of the 2.1 m pedestrian gate (444-1400 px), centre
    # 1450 above the path
    "06-intercom": wall_scene("m6.jpg", ppm=455, floor_v=1400,
                              products=[dict(blend=DS, pixel=(1324, 1400 - 1.45 * 455))],
                              lights=SUN, **DAYLIGHT),
    # 07a Keypad reader: front entry, latch side of the 2.4 m door (150-1256 px), 1150 AFFL
    "07a-reader": wall_scene("m7.jpg", ppm=461, floor_v=1256,
                             products=[dict(blend=RD, pixel=(1326 + 0.15 * 461, 1256 - 1.15 * 461))],
                             lights=SUN, **DAYLIGHT),
    # 07b Alarm touchscreen (1500 AFFL, 200 mm off the architrave) above the exit button (1100 AFFL, 120 mm
    # off) on the latch side of the front door, inside: the entry hall plate (m1), as 01
    "07b-alarm": wall_scene("m1.jpg", ppm=461, floor_v=1366,
                            products=[dict(blend=IN, pixel=(864 + 0.296 * 461, 1366 - 1.5 * 461)),
                                      dict(blend=XB, pixel=(864 + 0.12 * 461, 1366 - 1.1 * 461))],
                            lights=[dict(name="Key", loc=(-4, 1.0, 2.4), target=(0.5, 4.0, 1.3), energy=900, size=3)],
                            **INTERIOR),
    # 08 Bosch Blue Line: master bedroom, high on the wall (top 100 mm below the 2.52 m ceiling) left of the
    # 2.4 m door (250-1390 px)
    "08-sensor": wall_scene("m9.jpg", ppm=475, floor_v=1390,
                            products=[dict(blend=BO, pixel=(1900, 1390 - 2.37 * 475))],
                            lights=[dict(name="Window", loc=(-4.0, 1.0, 1.8), target=(0.5, 4.5, 2.3), energy=700, size=3)],
                            **INTERIOR),
    # 09 Wi-Fi access point: ceiling mounted in the upper floor hallway. The nearest right-hand door (2.4 m,
    # 440-1380 px) gives a camera height of 1.58 m and the ceiling at about 2.45 m.
    "09-access-point": dict(plate="m10.jpg", size=SIZE, hfov=75, cam_h=1.58, out_dir=LAYERS,
                            products=[dict(blend=AP, pos=(0.2, 3.0, 2.45))],
                            catchers=[("z", 2.45, (0.2, 3.0), 6)],
                            lights=[dict(name="Window", loc=(0, 9, 1.2), target=(0, 3, 2.45), energy=1500, size=3),
                                    dict(name="Floor bounce", loc=(0, 2.0, 0.1), target=(0.2, 3.0, 2.45), energy=600, size=4)],
                            calib=dict(axis="z", offset=(0.4, 0, 0)),
                            **INTERIOR),
}
