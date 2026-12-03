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
3. **Composite** (`scripts/build_scenes.sh`): product layer over the plate, cropped to the schedule's frame,
   with a gold ring on the small fittings (as in the 2A Allen Ave schedule).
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
| 9 | Street gate pier / inside the front door | Inner Range SIFER; EliteX + X2 exit button | to scale (2.1 m gate, 2.4 m door) |
| 10 | Study corner | Bosch Blue Line Gen2 + zencontrol PIR | approximate |
| 11 | Master bedroom ceiling | Araknis AN-520-AP-I | approximate |

## Rebuild

```
cd scripts
for s in 01-keypad 02-touchscreen 03-speakers 04-outdoor 05-camera 06-doorbell 07a-reader 07b-alarm 08-sensors 09-access-point; do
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
