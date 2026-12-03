"""Write the room scenes and cover image into the FF&E schedule PDF (Q7091 Rev A).

  * Cover: the background image (xref 104, used only by page 1) is replaced by the client's render of the
    house, upscaled; the template's vector gradient and text stay on top.
  * Selection pages: each "ROOM SCENE TO FOLLOW" frame gets its room scene laid over it, and the
    "Room scene to follow." captions and the "Room scenes are to follow." footnotes are rewritten in the
    document's own Montserrat.

Usage: python3 build_schedule_pdf.py <source.pdf> <out.pdf>
"""
import io
import os
import sys

import pymupdf as fitz
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(HERE, "..")
src, dst = sys.argv[1], sys.argv[2]
doc = fitz.open(src)

# ---- fonts: reuse the embedded Montserrat subset
mont = None
for xref, ext, typ, name, *_ in doc.get_page_fonts(2):
    if name.endswith("+Montserrat"):
        mont = doc.extract_font(xref)[3]
assert mont, "Montserrat not found"
FONT = fitz.Font(fontbuffer=mont)

# ---- cover
house = Image.open(os.path.join(P, "cover", "house_upscaled_4k.jpg")).convert("RGB")
cw = int(house.height * 2400 / 1697)
house = house.crop((house.width - cw, 0, house.width, house.height)).resize((2400, 1697), Image.LANCZOS)
buf = io.BytesIO(); house.save(buf, "JPEG", quality=90)
doc[0].replace_image(104, stream=buf.getvalue())

# ---- touchscreen product photos (page 4): the manufacturer renders are on black; key the black out and set
# them on the warm grey the keypad cards use (page 3), so the selection pages match.
import numpy as np
from PIL import ImageDraw
from scipy import ndimage
from scipy.spatial import ConvexHull

CARD_GREY = (0x96, 0x90, 0x89)
pg = doc[3]
greys = [dr["rect"] for dr in doc[2].get_drawings() if dr.get("fill") and dr["rect"].y0 > 500
         and abs(dr["fill"][0] - CARD_GREY[0] / 255) < 0.01]
assert greys, "keypad card grey not found"
cards = [dr["rect"] for dr in pg.get_drawings() if dr.get("fill") == (0.0, 0.0, 0.0) and dr["rect"].y0 > 500]
photos = [(im[0], pg.get_image_rects(im[0])[0]) for im in pg.get_images(full=True)
          if pg.get_image_rects(im[0]) and pg.get_image_rects(im[0])[0].y0 > 500]
assert len(cards) == 2 and len(photos) == 2, (cards, photos)
for c in cards:
    pg.draw_rect(c + (-0.8, -0.8, 0.8, 0.8), color=None, fill=[v / 255 for v in CARD_GREY], overlay=True)
for xref, rect in photos:
    a = np.asarray(Image.open(io.BytesIO(doc.extract_image(xref)["image"])).convert("RGB")).astype(float)
    v = a.max(2)
    # the product is a convex panel: its silhouette is the convex hull of the non-black pixels. Outside it is
    # background; a 3 px band at the hull edge takes its alpha from brightness, for a soft edge.
    ys, xs = np.nonzero(v > 24)
    pts = np.column_stack([xs, ys])
    hull = pts[ConvexHull(pts).vertices]
    m = Image.new("L", (a.shape[1], a.shape[0]), 0)
    ImageDraw.Draw(m).polygon([tuple(p) for p in hull], fill=255)
    inside = np.asarray(m) > 0
    rim = inside & ~ndimage.binary_erosion(inside, iterations=3)
    alpha = np.where(inside, 1.0, 0.0)
    alpha = np.where(rim, np.clip(v / 40.0, 0, 1), alpha)
    alpha = np.where(~inside, np.clip(v / 40.0, 0, 1), alpha)[..., None]
    out = a + (1 - alpha) * np.array(CARD_GREY, float)
    buf = io.BytesIO()
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(buf, "JPEG", quality=92)
    pg.insert_image(rect, stream=buf.getvalue(), overlay=True)

SCENES = {  # page (1-based): [(scene, caption)]; a list of pairs in one frame = side-by-side images
    3: [("01-keypad", "Keypad in its Snow White faceplate beside the entry hall door, drawn to scale against the "
                      "2.4 m door.")],
    4: [("02-touchscreen", "In-wall touchscreen in white as quoted, beside the pantry door at 1400 mm, drawn to scale "
                           "against the 2.4 m door.")],
    5: [("03-speakers", "A stereo pair of Phantom E-80 round grilles in white as quoted, in the formal living ceiling. "
                        "Sizes approximate.")],
    6: [("04-outdoor", "Triad OD26 pair in white as quoted, high on the terrace wall under the soffit. Sizes approximate.")],
    7: [("05-camera", "820 fixed-lens turret camera in white as quoted, under a terrace soffit. Size approximate.")],
    8: [("06-doorbell", "Video doorbell in black as quoted, beside the front door at 1450 mm, drawn to scale against "
                        "the 2.4 m door.")],
    9: [("07a-reader", "Keypad reader in black as quoted, on the gate pier at 1150 mm, drawn to scale against the "
                       "2.1 m gate."),
        ("07b-alarm", "Alarm keypad at 1500 mm above the exit button at 1100 mm, on the laundry cupboard. Drawn to "
                      "scale against the 900 mm bench.")],
    10: [[("08a-bosch", "Security sensor, wall: Bosch Blue Line Gen2 in white, tucked into the corner where the "
                        "study walls meet the ceiling. Size approximate."),
          ("08b-optex", "Security sensor, ceiling: Optex AP-360B in white, recessed in the middle of the master "
                        "bedroom ceiling. Size approximate.")]],
    11: [("09-access-point", "Access point in white as quoted, ceiling mounted inside the study cupboard, on the underside of its top. "
                             "Size approximate.")],
}
GAP = 14.0  # pt between side-by-side images
NOTE = ("Product pictures are the manufacturers' own and are not to scale: the sizes at left govern. Room scenes are "
        "computer generated: each room is drawn after the architect's render of the house and the fittings in it are "
        "our 3D models of the products. Positions are illustrative and, unless a caption says a fitting is drawn to "
        "scale, so are sizes. Confirm every finish against a physical sample.")
INK, GREY = (0x1a / 255, 0x1a / 255, 0x2e / 255), (0x8a / 255, 0x8a / 255, 0x8a / 255)


def write(page, rect, text, size, color):
    page.insert_font(fontname="MontS", fontbuffer=mont)
    rc = page.insert_textbox(rect, text, fontname="MontS", fontsize=size, color=color, lineheight=1.35)
    assert rc >= 0, (page.number + 1, text[:40], rc)


missing = set()
for pno, scenes in SCENES.items():
    page = doc[pno - 1]
    frames = page.get_image_rects(107) or page.get_image_rects(127)
    frames = sorted(frames, key=lambda r: r.y0)
    caps = [l for b in page.get_text("dict")["blocks"] for l in b.get("lines", [])
            if "".join(s["text"] for s in l["spans"]).strip() == "Room scene to follow."]
    caps = sorted(caps, key=lambda l: l["bbox"][1])
    notes = [b for b in page.get_text("dict")["blocks"]
             if "Room scenes are to follow" in " ".join(s["text"] for l in b.get("lines", []) for s in l["spans"])]
    assert len(frames) == len(scenes) == len(caps) and len(notes) == 1, (pno, len(frames), len(caps), len(notes))
    note_rect = fitz.Rect(notes[0]["bbox"])
    for c in caps:
        page.add_redact_annot(fitz.Rect(c["bbox"]))
    page.add_redact_annot(note_rect)
    page.apply_redactions(images=fitz.PDF_REDACT_IMAGE_NONE, graphics=fitz.PDF_REDACT_LINE_ART_NONE)
    for entry, fr, c in zip(scenes, frames, caps):
        cb = fitz.Rect(c["bbox"])
        if isinstance(entry, list):   # split the frame into side-by-side images, each with its own caption
            page.draw_rect(fr, color=None, fill=(1, 1, 1))
            n = len(entry)
            w = (fr.width - GAP * (n - 1)) / n
            parts = [(e, fitz.Rect(fr.x0 + i * (w + GAP), fr.y0, fr.x0 + i * (w + GAP) + w, fr.y1))
                     for i, e in enumerate(entry)]
        else:
            parts = [(entry, fr)]
        for (scene, caption), r in parts:
            page.insert_image(r, filename=os.path.join(P, "scenes", f"{scene}.jpg"), keep_proportion=False)
            write(page, fitz.Rect(r.x0, cb.y0 - 0.6, r.x1, cb.y0 + 26), caption, 8.4, INK)
            missing |= {ch for ch in caption if not FONT.has_glyph(ord(ch))}
    if note_rect.width > 400:   # full-width footnote under the product pictures
        nr = fitz.Rect(note_rect.x0, note_rect.y0 - 0.5, frames[0].x1, note_rect.y0 + 24)
    else:                       # narrow column (page 9)
        nr = fitz.Rect(note_rect.x0, note_rect.y0 - 0.5, note_rect.x1 + 1, note_rect.y0 + 60)
    write(page, nr, NOTE, 6.6, GREY)
    missing |= {ch for ch in NOTE if not FONT.has_glyph(ord(ch))}

# cover credit, bottom left (as on the 2A Allen Ave schedule)
c0 = doc[0]
c0.insert_font(fontname="MontS", fontbuffer=mont)
c0.insert_text((67.7, 787.5), "Cover image is the architect's render of the house from the street.", fontname="MontS",
               fontsize=6.6, color=(0.86, 0.86, 0.88))
missing |= {ch for ch in "Cover image is the architect's render of the house from the street." if not FONT.has_glyph(ord(ch))}
print("missing glyphs:", missing or "none")
doc.save(dst, garbage=3, deflate=True)
print("saved", dst)
