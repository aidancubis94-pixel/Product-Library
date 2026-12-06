"""Render an FF&E schedule PDF from a schedule data file (YAML).

    python3 build_ffe_schedule.py <schedule.yaml> [out.pdf] [--html out.html]

The data file holds the project details, the schedule table and one entry per selection page; see
examples/generic.yaml (every field, as placeholders) and README.md. scope_to_schedule.py writes a data file
from a project's scope.

Text written [in square brackets] is a placeholder: it prints highlighted so it is easy to find and fill in.
Images are optional: a missing room scene prints a "Room scene to follow" frame and a missing product picture a
"Product picture to follow" card. Image paths are relative to the data file.

Needs: weasyprint, jinja2, pyyaml.
"""
import argparse
import math
import os
import re
import sys

import yaml
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup, escape

HERE = os.path.dirname(os.path.abspath(__file__))

DEFAULTS = {
    "company": "SPAICE Electrical",
    "title": "FF&E Schedule",
    "subtitle": "Automation and security fittings",
    "document": "FF&E Schedule: Automation and Security Fittings",
    "prepared_for": "Architect review",
    "status": "for review",
    "cover_intro": ("The fittings that will be seen on the walls, ceilings and gates of the house: what the quote "
                    "carries, the finish it is priced in, and the other finishes each one comes in."),
}
SCHEDULE_DEFAULTS = {
    "covers": ("Every automation and security fitting in the {company} scope that is visible in the finished house, "
               "with its quantity, the finish it is quoted in and the alternatives. Each of the {n} selections has "
               "its own page."),
    "left_out": ["Equipment in the rack and in the control enclosures.",
                 "Cable, back boxes and concealed parts.",
                 "Light fittings, blinds and curtains, which are not in this quote."],
    "how_to_use": ["Finishes shown as quoted are what the price carries.",
                   "Alternative finishes have not been priced. A change is priced on request.",
                   "Positions come from the automation plans and are confirmed at set-out.",
                   "Samples can be supplied for any finish."],
    "footnote": ("Quantities are read from our quotation{quote}. “None identified” means we found no other "
                 "finish in the manufacturer’s published data. “Not reviewed” means alternatives were "
                 "not looked for."),
}
NOTE = ("Product pictures are the manufacturers’ own and are not to scale: the sizes at left govern. Room scenes "
        "are computer generated: each room is drawn after the architect’s render of the house and the fittings "
        "in it are our 3D models of the products. Positions are illustrative and, unless a caption says a fitting "
        "is drawn to scale, so are sizes. Confirm every finish against a physical sample.")
NOTE_TO_FOLLOW = ("Product pictures are the manufacturers’ own and are not to scale: the sizes at left govern. "
                  "Room scenes are to follow. Confirm every finish against a physical sample.")

# geometry (pt), from the source schedule
RIGHT_X, RIGHT_W = 413.9, 725.6
SCENE_Y, SCENE_H = 76.5, 425.2
CARDS_Y = 532.9
GAP = 14.2
TABLE_TOP, TABLE_BOTTOM = 104.3, 758.0
COLS = [54.4, 194.2, 155.3, 124.3, 132.0, 46.6, 69.9]
COLS_NOALT = [54.4, 214.2, 267.3, 124.3, 0, 46.6, 69.9]   # alternatives: false
NOALT_TEXT = {
    "cover_intro": ("The fittings that will be seen on the walls, ceilings and gates of the house: what the quote "
                    "carries and the finish it is priced in."),
    "covers": ("Every automation and security fitting in the {company} scope that is visible in the finished house, "
               "with its quantity and the finish it is quoted in. Each of the {n} selections has its own page."),
    "how_to_use": ["Finishes shown as quoted are what the price carries. A change of finish is priced on request.",
                   "Positions come from the automation plans and are confirmed at set-out.",
                   "Samples can be supplied for any finish."],
    "footnote": "Quantities are read from our quotation{quote}.",
}


def ph(text):
    """Escape, then highlight [placeholders]."""
    if text is None:
        return ""
    s = str(escape(str(text)))
    return Markup(re.sub(r"\[([^\]]+)\]", r'<span class="ph">[\1]</span>', s))


def code_list(codes):
    """KP-01 | SP-01 TO SP-04 | CM-01, CM-02 (runs of three or more collapse to 'A TO B')."""
    out, run = [], []
    def flush():
        if len(run) >= 3:
            out.append(f"{run[0][0]}-{run[0][1]:02d} to {run[-1][0]}-{run[-1][1]:02d}")
        else:
            out.extend(f"{p}-{n:02d}" for p, n in run)
    for c in codes:
        m = re.match(r"^([A-Z]+)-(\d+)$", str(c))
        if not m:
            flush(); run = []; out.append(str(c)); continue
        p, n = m.group(1), int(m.group(2))
        if run and run[-1][0] == p and run[-1][1] == n - 1:
            run.append((p, n))
        else:
            flush(); run = [(p, n)]
    flush()
    return ", ".join(out)


def row_height(r, cols=COLS):
    """Estimated height of a schedule-table row, for paging the table."""
    lines = 1
    for text, w in zip([r.get(k, "") for k in ("code", "item", "product", "finish", "alternatives", "qty", "page")], cols):
        if not w:
            continue
        chars_per_line = max((w - 12.8) / 4.55, 1)
        lines = max(lines, math.ceil(len(str(text or "")) / chars_per_line))
    return 10.96 * lines + 10.8


def resolve(path, base):
    if not path:
        return None
    p = path if os.path.isabs(path) else os.path.join(base, path)
    if not os.path.exists(p):
        print(f"  warning: image not found, printing a placeholder: {path}", file=sys.stderr)
        return None
    return "file://" + os.path.abspath(p)


def build(data_path, out_pdf, html_out=None):
    base = os.path.dirname(os.path.abspath(data_path))
    with open(data_path) as f:
        data = yaml.safe_load(f)
    doc = dict(DEFAULTS)
    doc.update({k: v for k, v in (data.get("project") or {}).items() if v is not None})
    doc.setdefault("project", "[Project address]")
    doc.setdefault("project_short", doc["project"])
    rev = doc.get("revision", "[Rev]")
    date = doc.get("date", "[Date]")
    doc.setdefault("issue", f"Rev {rev}, {doc['status']}, {date}")
    doc.setdefault("cover_meta", [f"For {doc['prepared_for']}", f"Revision {rev} · {date}", doc["company"]])
    doc["cover_image"] = resolve(doc.get("cover_image"), base)

    sels = [s for s in (data.get("selections") or []) if s.get("page", True)]
    n_sel = len(sels)
    show_alt = data.get("alternatives", True) is not False
    doc["show_alternatives"] = show_alt
    sch = dict(SCHEDULE_DEFAULTS)
    if not show_alt:
        sch.update({k: v for k, v in NOALT_TEXT.items() if k != "cover_intro"})
        if not (data.get("project") or {}).get("cover_intro"):
            doc["cover_intro"] = NOALT_TEXT["cover_intro"]
        for s in sels:
            s["alternatives"] = []
            s["pictures"] = [p for p in (s.get("pictures") or [])
                             if "ALTERNATIVE" not in str(p.get("tag", "")).upper()]
    sch.update(data.get("schedule") or {})
    quote = doc.get("quote_ref")
    sch["covers"] = sch["covers"].format(company=doc["company"], n=n_sel)
    sch["footnote"] = sch["footnote"].format(quote=f" {quote}" if quote else "")
    doc["schedule"] = sch

    # ---- schedule table rows (selection items first, in page order, then table-only items)
    rows = []
    for i, s in enumerate(sels, 1):
        for it in s.get("items") or []:
            rows.append(dict(it, page=f"Selection {i:02d}"))
    for s in (data.get("selections") or []):
        if not s.get("page", True):
            rows += [dict(it, page="") for it in s.get("items") or []]
    rows += [dict(it, page="") for it in data.get("table_only") or []]
    for r in rows:
        q = r.get("qty")
        if isinstance(q, (int, float)):
            r["qty"] = f"{q:g}x"

    # ---- pages
    pages = [dict(kind="cover")]
    chunks, cur, h = [], [], 0.0
    for r in rows:
        rh = row_height(r, COLS if show_alt else COLS_NOALT)
        if cur and h + rh > TABLE_BOTTOM - TABLE_TOP:
            chunks.append(cur); cur, h = [], 0.0
        cur.append(r); h += rh
    chunks.append(cur)
    for i, c in enumerate(chunks):
        pages.append(dict(kind="schedule", rows=c, first=i == 0, last=i == len(chunks) - 1, note_y=766,
                          title="What will be seen" + (" (continued)" if i else ""),
                          run=f"{doc['title']} · The schedule · Rev {rev}"))

    for i, s in enumerate(sels, 1):
        s = dict(s)
        s.setdefault("as_quoted", [])
        s.setdefault("alternatives", [])
        s.setdefault("to_confirm", [])
        codes = [it.get("code") for it in s.get("items") or [] if it.get("code")]
        eyebrow = f"Selection {i:02d}" + (f" · {code_list(codes)}" if codes else "")
        scenes = [dict(sc) for sc in (s.get("scenes") or [{}])]
        for sc in scenes:
            sc["image"] = resolve(sc.get("image"), base)
        stacked = s.get("layout") == "stacked" and len(scenes) == 2
        if stacked:
            sw, sh = 453.7, 302.5
            for k, sc in enumerate(scenes):
                sc.update(x=RIGHT_X, y=SCENE_Y + k * (sh + 36.8), w=sw, h=sh)
            cards = dict(x=RIGHT_X + sw + 13.4, y=SCENE_Y, w=RIGHT_W - sw - 13.4)
        else:
            n = len(scenes)
            sw = (RIGHT_W - GAP * (n - 1)) / n
            for k, sc in enumerate(scenes):
                sc.update(x=RIGHT_X + k * (sw + GAP), y=SCENE_Y, w=sw, h=SCENE_H)
            cards = dict(x=RIGHT_X, y=CARDS_Y, w=RIGHT_W)
        pics = []
        for p in s.get("pictures") or []:
            p = dict(p)
            p["image"] = resolve(p.get("image"), base)
            p.setdefault("quoted", "QUOTED" in str(p.get("tag", "")).upper() and "ALTERNATIVE" not in str(p.get("tag", "")).upper())
            p.setdefault("bg", s.get("card_bg"))
            pics.append(p)
        if len(pics) > (4 if stacked else 5):
            print(f"  warning: {s['title']}: {len(pics)} product pictures; the page holds {4 if stacked else 5}",
                  file=sys.stderr)
        # footnote: under the cards, below the longest caption (or in the card column when stacked)
        cap_lines = max([math.ceil(len(str(p.get("caption") or "")) * 4.6 / max(
            (cards["w"] - GAP * (len(pics) - 1)) / max(len(pics), 1), 1)) for p in pics] or [1])
        if stacked:
            note_box = None   # flows in the card column
        else:
            note_box = dict(x=RIGHT_X, y=max(747.5, CARDS_Y + 175.8 + 18 + 11.3 * cap_lines + 8), w=RIGHT_W)
        any_scene = any(sc.get("image") for sc in scenes)
        note = s.get("note") or data.get("note") or (NOTE if any_scene else NOTE_TO_FOLLOW)
        pages.append(dict(kind="selection", sel=s, eyebrow=eyebrow, scenes=scenes, stacked=stacked, cards=cards,
                          pictures=pics, note=note, note_box=note_box,
                          run=f"{doc['title']} · Selection {i:02d} of {n_sel:02d} · Rev {rev}"))
    for k, p in enumerate(pages, 1):
        p["n"] = k

    env = Environment(loader=FileSystemLoader(HERE), autoescape=True)
    env.filters["ph"] = ph
    html = env.get_template("template.html.j2").render(doc=doc, pages=pages, total=len(pages))
    if html_out:
        with open(html_out, "w") as f:
            f.write(html)
    from weasyprint import HTML
    HTML(string=html, base_url=HERE + "/").write_pdf(out_pdf)
    print(f"saved {out_pdf}: {len(pages)} pages ({len(chunks)} schedule, {n_sel} selections, {len(rows)} table rows)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("data")
    ap.add_argument("out", nargs="?")
    ap.add_argument("--html", default=None, help="also write the rendered HTML (for checking)")
    a = ap.parse_args()
    build(a.data, a.out or os.path.splitext(a.data)[0] + ".pdf", a.html)
