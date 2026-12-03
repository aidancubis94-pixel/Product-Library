# 6A Hillside Avenue, Vaucluse: FF&E schedule room scenes

Room scenes and cover image for the *FF&E Schedule: Automation and Security Fittings* (quote Q7091, Rev A).

**Output:** [`6A-Hillside-Ave_FFE-Schedule_Automation-Fittings_Q7091_RevA_room-scenes.pdf`](6A-Hillside-Ave_FFE-Schedule_Automation-Fittings_Q7091_RevA_room-scenes.pdf)
(the source schedule in `source/` with the cover image and the 10 room scenes added).

## How the scenes are made

1. **Room plates** (`plates/`): photoreal rooms generated with Higgsfield (GPT Image 2.6, high quality, 2K),
   using the client's render of the house (`cover/house_reference.png`) as the style reference, so every
   room carries the house's white render, honed sandstone, oak battens and harbour outlook. The prompts ask for
   empty walls and ceilings where the fittings go.
2. **Products** come from the Blender library in `models/`, not from photos. Each is placed in 3D with a
   camera matched to the plate (`scripts/place_products.py`, scenes in `scripts/scenes.py`):
   * wall scenes: scale from the 2.4 m door (2.1 m gate) in the plate; heights from the RCP legend
     (switches 1000, touchscreens 1400 AFFL) or typical heights where the RCPs give none;
   * ceiling scenes: 75 degree field of view (solved from the study corner, `scripts/solve_corner.py`) and the
     2.6 m ceiling (FCL 2600 AFFL on the RCPs);
   * the mounting surface is a shadow catcher, and exposure is calibrated against the plate's own wall brightness.
3. **Composite** (`scripts/build_scenes.sh`): product layer over the plate, cropped in close on the products
   to the schedule's frame. The products are rendered at twice the plate's resolution and the plate is upscaled
   with Higgsfield (4K) to match, so the close crops stay sharp. (`layers/` and `plates/up/` are regenerable and
   not committed; without `plates/up/` the composite falls back to a Lanczos upscale.)
4. **PDF** (`scripts/build_schedule_pdf.py`): the cover background image is swapped for the house render
   (upscaled 4x with Higgsfield); scenes are laid over the "Room scene to follow" frames; captions and footnotes are
   rewritten in the document's embedded Montserrat.

| Page | Scene | Products (model) | Scale |
|---|---|---|---|
| 3 | Entry hall, beside the door | Control4 Contemporary keypad 1-1-3-U, Snow White | to scale (2.4 m door) |
| 4 | Kitchen, beside the pantry door | Control4 T5 8" in-wall, white | to scale (2.4 m door) |
| 5 | Formal living ceiling | DALI Phantom E-80 round grille x2 | approximate |
| 6 | Covered terrace | Triad OD26 white x2 | approximate |
| 7 | Terrace soffit | Luma 820 turret, white | approximate |
| 8 | Front entry pier | Control4 Chime, black | to scale (2.4 m door) |
| 9 | Street gate pier / laundry cupboard | Inner Range SIFER; EliteX (1500) above X2 exit button (1100) | to scale (2.1 m gate, 900 mm bench) |
| 10 | Study wall/ceiling corner; master bedroom ceiling (two images) | Bosch Blue Line Gen2; Optex AP-360B | approximate |
| 11 | Study cupboard, ceiling mounted on the underside of the cupboard top | Araknis AN-520-AP-I | approximate |

Plates: p1 entry hall, p2 kitchen, p3 living ceiling, p4 terrace, p5 soffit, p6 front entry, p7 gate,
p9 study corner, p10 master bedroom, p11 laundry, p12 study cupboard.

## Rebuild

```
cd scripts
for s in 01-keypad 02-touchscreen 03-speakers 04-outdoor 05-camera 06-doorbell 07a-reader 07b-alarm 08a-bosch 08b-optex 09-access-point; do
  python place_products.py $s      # Blender (bpy 5.3) python; writes layers/<scene>_layer.png
done
./build_scenes.sh                  # PIL; writes scenes/<scene>.jpg
python3 build_schedule_pdf.py ../source/6A-Hillside-Ave_FFE-Schedule_Automation-Fittings_Q7091_RevA.pdf \
        ../6A-Hillside-Ave_FFE-Schedule_Automation-Fittings_Q7091_RevA_room-scenes.pdf   # needs pymupdf
```

## Notes

* The rooms are AI-generated after the exterior render; they are not the architect's interiors (none were supplied).
* The Episode garden satellite (SP-06) is not in the terrace scene and is not yet modelled.
* `source/` also holds the RCPs (A253, A255) and site plan used for ceiling heights and mounting heights.
* Access points are always shown ceiling mounted, including inside joinery.
* The touchscreen product photos (page 4) are keyed off their black background onto the same warm grey
  (#969089) as the keypad cards, by `build_schedule_pdf.py`.
