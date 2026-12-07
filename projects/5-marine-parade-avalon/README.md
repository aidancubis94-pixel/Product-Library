# 5-7 Marine Parade, Avalon: FF&E schedule

FF&E schedule (automation and security fittings) for SPAICE quotation 7106, Rev A, built with the generic
template in `templates/ffe-schedule/`.

| Path | Contents |
|---|---|
| `source/` | The quotation (7106) and Tovo's lighting plans (261127_TL.5MARINE) |
| `reference/` | Tovo's reference photos, extracted from the bottom of the lighting plans |
| `ffe/scope.csv` | The visible fittings read from the quotation (16 lines) |
| `ffe/schedule.yaml` | Schedule data: generated from `scope.csv`, then edited (pictures, scenes, captions) |
| `ffe/5-7-Marine-Parade_FFE-Schedule_Q7106_RevA.pdf` | The schedule |
| `plates/` | Room backplates (Higgsfield, GPT Image 2.6), styled from the Tovo reference photos |
| `scripts/` | `scenes.py` (scene geometry), `place_products.py` and `composite.py` (from the 6A project), `build_scenes.sh` |
| `scenes/` | Finished room scenes used in the schedule |

Product pictures are the manufacturers' original images in `ffe/pictures/` (never renders; see `CLAUDE.md` at the repo root): the DS3 and keypad (Snow White) images were supplied by the user, the rest are taken from the manufacturer datasheets in `spec-sheets/`. Still to follow: Inner Range Inception 7 inch, X2 exit button, UniFi U6 Pro (no datasheet image on file). Renders of the Blender models are used only in the room scenes. Each page also has an "Other colours" card (alternatives only): chart specs in `ffe/colours/*.yaml`, built with `templates/ffe-schedule/colour_chart.py` into `ffe/pictures/colours/`.
The rooms show the style of the house from the reference photos; they are not drawings of its rooms.

## Rebuild

```
cd scripts
for s in 01-keypad 02-touchscreen 03-speakers 04-outdoor 05-camera 06-intercom 07a-reader 07b-alarm 08-sensor 09-access-point; do
  python place_products.py -- $s      # Blender (bpy 5.3) python; writes layers/<scene>_layer.png
done
./build_scenes.sh                     # PIL; writes scenes/<scene>.jpg
cd ../ffe
python3 ../../../templates/ffe-schedule/build_ffe_schedule.py schedule.yaml 5-7-Marine-Parade_FFE-Schedule_Q7106_RevA.pdf
```

`layers/` and `plates/up/` (4K Higgsfield upscales of the plates) are not committed; without `plates/up/` the
composite falls back to a Lanczos upscale.

## Open items

* In-ceiling speaker grille, round or square (SP-01, SP-02).
* Camera finish, white or black (CM-01).
* Position of the Inception alarm touchscreen (AC-02); the scene shows it in the laundry as an example.
* Ceiling positions of the seven access points (AP-01).
* Cover image: an architect's render of the house.
* Alternatives not reviewed: DS3 door station, Inception touchscreen, exit button, U6 Pro.
* The DS3 2-module flush frame is modelled at the DS2 size (130 x 257 mm); the DS3 size is to confirm
  (`models/OPEN-ITEMS.md`, item 2).
* Square Phantom grille and the Fasttel FTB23KF keypad are not modelled, so their pictures are to follow.

Room scenes 01, 06, 07a and 08 (08 on plate m11, a corner of the master bedroom, since sensors go in corners) place the manufacturer's own product image in the plate
(`scripts/composite_image.py`, cut-outs in `ffe/pictures/*_cutout.png`) instead of our rendered model, because the
image shows the product better. The others still use the models: 02 (the T5 images are angled), 03 and 05
(products seen from below), 04 (Triad has no front-on white image), 07b and 09 (no manufacturer image yet).
