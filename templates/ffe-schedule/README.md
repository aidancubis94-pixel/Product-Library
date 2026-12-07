# FF&E schedule template

A generic version of the SPAICE *FF&E Schedule: Automation and Security Fittings* (first issued for
6A Hillside Ave, Q7091 Rev A), with no product details in it. It is populated from a project's scope.

**Blank template:** [`examples/FFE-Schedule_generic-template.pdf`](examples/FFE-Schedule_generic-template.pdf).
Every field to be filled in is shown [in brackets], highlighted.

## The document

| Page | Contents |
|---|---|
| Cover | Project, title, intro, issue lines; the architect's render of the house (or "Cover image to follow") |
| The schedule ("What will be seen") | What it covers / leaves out / how to use it, and the table: code, item, product, finish as quoted, alternatives, qty, selection page. Long tables continue onto further pages. |
| One selection page per kind of fitting | What you are looking at, As quoted, Alternative finishes, To confirm; a room scene (or two side by side, or two stacked); up to five product pictures (four when stacked) |

Layout, fonts (Montserrat, Oswald; SIL Open Font License, `assets/fonts/`) and colours are taken from the
issued 6A schedule.

## Populating it from a scope

```
# 1. Write the scope: one line per visible fitting (scope-template.csv; example in examples/6a-hillside-scope.csv)
# 2. Scope -> schedule data (YAML), and a first PDF:
python3 scope_to_schedule.py scope.csv schedule.yaml --pdf schedule.pdf \
    --project "6A Hillside Avenue, Vaucluse" --quote Q7091 --rev A --date "3 December 2026"
# 3. Read and edit schedule.yaml (wording, pictures, room scenes, cover image), then rebuild:
python3 build_ffe_schedule.py schedule.yaml schedule.pdf
```

* **Categories** (`categories.yaml`): each scope line is put on a selection page by its category, or by its code
  prefix when no category is given (KP keypads, TS touchscreens, SP speakers, CM cameras, DS doorbells,
  AC access, SN sensors, AP access points, SR sirens, RS contacts). Each category carries the generic page
  wording: title, "What you are looking at", "To confirm". SP is shared: give `ceiling-speakers`,
  `outdoor-speakers` or `tv-audio` in the category column. Sirens, contacts and TV audio are listed in the table
  but get no page (`page: false`). Add a category by adding an entry.
* **Alternatives:** blank prints "Not reviewed"; "None identified" means they were looked for and none exist.
  Several are separated with `;`. To leave alternatives out of a schedule altogether, put `alternatives: false`
  at the top of the YAML: the table loses its Alternatives column, the selection pages lose their "Alternative
  finishes" lists and alternative pictures, and the cover and schedule wording stop mentioning them.
* **Pictures and scenes:** `picture` / `alt_picture` in the scope, or `pictures:` / `scenes:` in the YAML, as
  paths relative to the YAML file. Missing ones print "to follow" frames. Room scenes are made with the
  Blender library and the room-scene workflow in `projects/6a-hillside-ave/` (see its README). **Product pictures must be
  the manufacturers' original images, never renders** (see `CLAUDE.md`); renders from `models/` are only for
  the landscape room scenes. If no original can be found, leave the "to follow" frame.
* **Other colours:** every selection page gets a card of the *alternative* colours beside the product picture
  (the quoted colour is already pictured, so it isn't repeated). Write a small chart YAML (format in the
  docstring of `colour_chart.py`) and run `python3 colour_chart.py <chart.yaml> <chart.png>`, then list the PNG
  under `pictures:` with `tag: Other colours` (add `wide: true` to both for many colours). Use the manufacturer's
  colour images where they exist (`image:`); otherwise drawn samples (`rgb:` + `shape:`), captioned "Indicative
  tones, confirm against samples". Colours and codes come from the manufacturer's data only. One colour only:
  no card, say so in the product caption. Unknown options go in `to_confirm` as a [bracketed] item.
* **Two scenes:** list two under `scenes:`; they sit side by side, or one above the other with
  `layout: stacked` (product pictures then go in a column on the right).
* **Card background:** `card_bg: grey` (the keypad pages; colours read best on it), `white` (default), `light`,
  `dark`, `render` (an image that fills the card edge to edge; kept for older schedules, since product
  pictures are no longer renders).
* **Text:** anything still [in brackets] prints highlighted, so an unfinished field can't go out unnoticed.

## Files

| File | |
|---|---|
| `build_ffe_schedule.py` | YAML -> PDF (WeasyPrint) |
| `scope_to_schedule.py` | scope CSV -> YAML (and PDF) |
| `categories.yaml` | category library: page wording per kind of fitting |
| `template.html.j2`, `style.css` | the page design |
| `scope-template.csv` | blank scope |
| `examples/generic-scope.csv` -> `generic.yaml` -> `FFE-Schedule_generic-template.pdf` | the blank template, built from a placeholder scope |
| `examples/6a-hillside-scope.csv` | a real scope (6A Hillside Ave) for testing |

Needs Python 3 with `weasyprint`, `jinja2`, `pyyaml` (`pip install weasyprint jinja2 pyyaml`).
