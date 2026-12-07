---
name: ffe-schedule
description: Produce a SPAICE FF&E schedule (automation and security fittings, A3 PDF) from an uploaded scope, quote or equipment list, using the generic template in templates/ffe-schedule. Use when the user asks for an FF&E schedule, a finishes/selections schedule for the architect, or to populate the FF&E template from a scope.
---

# FF&E schedule from a scope

The template, scripts and docs are in `templates/ffe-schedule/` (read its README first).

1. **Read the scope** the user uploaded (quote PDF, spreadsheet, CSV). Keep only fittings that are *visible in the
   finished house*: keypads, touchscreens, speakers, cameras, doorbells, readers and alarm keypads, exit buttons,
   sensors, access points, sirens, contacts. Leave out rack equipment, cable, back boxes, power supplies,
   licences and labour.
2. **Write the scope CSV** in the format of `templates/ffe-schedule/scope-template.csv`, one line per product
   line, into the project folder (`projects/<project-slug>/ffe/scope.csv`). Codes are `<PREFIX>-NN` per
   `categories.yaml`; give the category for SP lines (ceiling-speakers / outdoor-speakers / tv-audio). Take
   product, model, finish and quantity from the scope exactly. Alternatives: from the manufacturer's data if you
   checked it, "None identified" if you checked and found none, blank (= "Not reviewed") otherwise. Never invent
   a finish, size or quantity: leave it as a [placeholder] and list it for the user.
3. **Convert and build:**
   `python3 templates/ffe-schedule/scope_to_schedule.py <scope.csv> <schedule.yaml> --pdf <schedule.pdf> --project ... --quote ... --rev ... --date ...`
4. **Edit `schedule.yaml`** where the scope says more than the defaults (rooms, sizes, notes), add the cover
   image and any product pictures or room scenes the user has supplied, and rebuild with `build_ffe_schedule.py`.
   Render the pages (pymupdf) and look at them before sending.
5. Report what is still [in brackets], and offer room scenes (Blender library + the workflow in
   `projects/6a-hillside-ave/README.md`).

**Picture rule:** product pictures are always the manufacturers' original images (or ones the user supplies),
never renders. Renders from the Blender library are only for the landscape room scenes. If an original can't
be found, leave the "Product picture to follow" frame and tell the user.

**Colour rule:** every selection page has an "Other colours" card next to the product picture showing only the
alternatives to the quoted colour, made with `templates/ffe-schedule/colour_chart.py`: the manufacturer's colour
images if they have them, otherwise drawn samples captioned as indicative. Colours come only from manufacturer
data; one-colour products get no card (say so in the caption); unknown ranges go in to_confirm.
