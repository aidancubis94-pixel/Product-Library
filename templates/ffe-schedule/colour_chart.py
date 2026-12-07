"""Colour options card for an FF&E selection page.

    python3 colour_chart.py <chart.yaml> <out.png>

The chart sits beside the product picture (same card proportion, white background). Each item is either a
manufacturer image of that colour (`image:`, preferred whenever the manufacturer has one) or a drawn sample
(`rgb:` in an outline `shape:`). Colours and codes must come from the manufacturer's data; drawn tones are
indicative only, so say so in the card caption.

chart.yaml:
    wide: true                                       # optional: for a double-width card (`wide: true` on the
                                                     # picture in the schedule too), for many colours
    rows:
      - heading: Metal faceplates · plate only     # optional
        items:
          - name: Snow White
            code: Satin · SW                         # second line (finish, code)
            rgb: [238, 238, 233]                     # drawn sample ...
            shape: faceplate                         # faceplate | round | frame2 | screen | box | dome | swatch
            selected: true                           # outlined and marked AS QUOTED
          - name: Black
            image: ../../spec-sheets/.../black.png   # ... or a manufacturer image (path relative to the YAML)
"""
import math
import os
import sys

import yaml
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = os.path.join(HERE, "assets", "fonts")
GOLD = (176, 141, 87)

# outline shapes: aspect (w/h) and an inner detail drawn in a darker tone
SHAPES = {
    "faceplate": 74.88 / 119.99,   # Control4 1-gang faceplate, keypad opening
    "round": 1.0,                  # round grille / turret / dome seen from below
    "frame2": 130 / 257,           # 2-module door station frame
    "screen": 210 / 146,           # in-wall touchscreen, landscape
    "box": 224 / 317,              # on-wall speaker cabinet
    "dome": 1.0,
    "swatch": 1.0,
}


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def draw_shape(d, shape, box, rgb, S):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    light = sum(rgb) > 600
    edge = (205, 205, 200) if light else (shade(rgb, 0.86) if sum(rgb) > 300 else shade(rgb, 1.6))
    detail = shade(rgb, 0.86) if sum(rgb) > 300 else shade(rgb, 1.6)
    if shape in ("round", "dome"):
        d.ellipse(box, fill=rgb, outline=edge, width=S)
        if shape == "round":            # perforated grille: a few rings of dots
            cx, cy, r = (x0 + x1) / 2, (y0 + y1) / 2, w / 2
            for ring in (0.25, 0.45, 0.65, 0.82):
                n = int(8 + ring * 30)
                for k in range(n):

                    a = 2 * math.pi * k / n
                    px, py = cx + r * ring * math.cos(a), cy + r * ring * math.sin(a)
                    d.ellipse([px - S, py - S, px + S, py + S], fill=detail)
        else:
            d.ellipse([x0 + w * 0.3, y0 + h * 0.3, x1 - w * 0.3, y1 - h * 0.3], outline=detail, width=S)
        return
    d.rectangle(box, fill=rgb, outline=edge, width=S)
    if shape == "faceplate":
        ow, oh = w * 0.46, h * 0.54
        d.rectangle([x0 + (w - ow) / 2, y0 + (h - oh) / 2, x0 + (w + ow) / 2, y0 + (h + oh) / 2], outline=detail, width=S)
    elif shape == "frame2":
        m = w * 0.1
        mh = (h - 3 * m) / 2
        for k in range(2):
            yy = y0 + m + k * (mh + m)
            d.rectangle([x0 + m, yy, x1 - m, yy + mh], outline=detail, width=S)
    elif shape == "screen":
        m = h * 0.07
        d.rectangle([x0 + m, y0 + m, x1 - m, y1 - m], fill=(24, 26, 30), outline=detail, width=S)
    elif shape == "box":
        m = w * 0.08
        d.rectangle([x0 + m, y0 + m, x1 - m, y1 - m], outline=detail, width=S)


def fit(aspect, bw, bh):
    """Largest w x h of this aspect inside bw x bh."""
    w, h = bw, bw / aspect
    if h > bh:
        h, w = bh, bh * aspect
    return w, h


def main(spec_path, out):
    spec = yaml.safe_load(open(spec_path))
    base = os.path.dirname(os.path.abspath(spec_path))
    rows = spec["rows"]
    S = 4
    # card proportion 232.4 x 175.8 (output 1860 x 1406); `wide: true` fills a double-width card (478.8 x 175.8)
    W, H = (1915 if spec.get("wide") else 930) * S, 703 * S
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    most = max(len(r["items"]) for r in rows)
    big = len(rows) <= 2 and most <= 3
    pt = 38 if most <= 2 and len(rows) == 1 else (30 if big else 24)   # few items: larger, legible labels
    f_name = ImageFont.truetype(os.path.join(FONTS, "Montserrat-Medium.ttf"), pt * S)
    f_code = ImageFont.truetype(os.path.join(FONTS, "Montserrat-Regular.ttf"), round(pt * 0.84) * S)
    f_head = ImageFont.truetype(os.path.join(FONTS, "Montserrat-SemiBold.ttf"), 18 * S)

    cols = max(len(r["items"]) for r in rows)
    nrows = len(rows)
    label_h = round(pt * 2.9) * S
    head_h = [34 * S if r.get("heading") else 0 for r in rows]
    margin_y = 34 * S
    pitch_x = (W - 60 * S) / cols
    box_w = pitch_x * 0.78
    box_h = (H - 2 * margin_y - sum(head_h) - nrows * label_h - (nrows - 1) * 22 * S) / nrows
    def load(path):
        src = Image.open(os.path.join(base, path))
        if src.mode in ("RGBA", "LA", "P"):
            src = src.convert("RGBA")
            bg = Image.new("RGBA", src.size, (255, 255, 255, 255))
            bg.alpha_composite(src)
            src = bg
        src = src.convert("RGB")
        # trim the white margin round a product shot so it fills its tile
        diff = Image.eval(src.convert("L"), lambda v: 255 if v < 245 else 0).getbbox()
        if diff:
            pad = 6
            src = src.crop((max(0, diff[0] - pad), max(0, diff[1] - pad),
                            min(src.width, diff[2] + pad), min(src.height, diff[3] + pad)))
        return src

    # first pass: size every item, so each row is only as tall as its tallest item
    layout = []
    for row in rows:
        sized = []
        for it in row["items"]:
            if it.get("image"):
                src = load(it["image"])
                w, h = fit(src.width / src.height, box_w, box_h)
                sized.append((it, w, h, src))
            else:
                k = 0.55 if len(row["items"]) == 1 else 1.0     # a lone drawn sample stays sample-sized
                w, h = fit(SHAPES[it.get("shape", "swatch")], box_w * 0.82 * k, box_h * 0.86 * k)
                sized.append((it, w, h, None))
        layout.append((row, sized, max(h for _, _, h, _ in sized)))
    sel_h = 30 * S if any(it.get("selected") for row in rows for it in row["items"]) else 0
    total = sum(rh + label_h for _, _, rh in layout) + sum(head_h) + (nrows - 1) * 22 * S + sel_h
    y = (H - total) / 2 + sel_h
    for r, (row, sized, rh) in enumerate(layout):
        if row.get("heading"):
            d.text((W / 2, y + 22 * S), row["heading"].upper(), font=f_head, fill=(120, 120, 120), anchor="mb")
            y += head_h[r]
        x_start = (W - len(sized) * pitch_x) / 2
        for c, (it, w, h, src) in enumerate(sized):
            cx = x_start + (c + 0.5) * pitch_x
            box = (cx - w / 2, y + (rh - h) / 2, cx + w / 2, y + (rh + h) / 2)
            if src is not None:
                im.paste(src.resize((int(w), int(h)), Image.LANCZOS), (int(box[0]), int(box[1])))
            else:
                draw_shape(d, it.get("shape", "swatch"), box, tuple(it["rgb"]), S)
            if it.get("selected"):
                p = 8 * S
                d.rectangle([box[0] - p, box[1] - p, box[2] + p, box[3] + p], outline=GOLD, width=2 * S)
                d.text((cx, box[1] - p - 6 * S), "AS QUOTED", font=f_head, fill=GOLD, anchor="mb")
            ly = y + rh + 14 * S
            d.text((cx, ly), it["name"], font=f_name, fill=(40, 40, 40), anchor="mt")
            if it.get("code"):
                d.text((cx, ly + round(pt * 1.3) * S), it["code"], font=f_code, fill=(120, 120, 120), anchor="mt")
        y += rh + label_h + 22 * S
    im.resize((W // 2, H // 2), Image.LANCZOS).save(out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
