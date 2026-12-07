"""Colour chart for the Control4 Contemporary keypad, to sit beside the hero picture.

Colours and codes are from the Control4 C4-KCB-C datasheet (spec-sheets/lighting/). The swatch tones are
indicative screen colours only (Control4 publishes no colour values): confirm against physical samples.
Chips are drawn in the 1-gang faceplate's proportion (74.88 x 119.99 mm) with the keypad opening.
"""
import sys
from PIL import Image, ImageDraw, ImageFont

FONTS = "templates/ffe-schedule/assets/fonts/"
COLOURS = [  # (code, name, finish, indicative RGB)
    ("WH", "White", "Gloss", (247, 247, 245)),
    ("SW", "Snow White", "Satin", (238, 238, 233)),
    ("IV", "Ivory", "Gloss", (238, 231, 212)),
    ("LA", "Light Almond", "Gloss", (231, 222, 203)),
    ("BI", "Biscuit", "Satin", (224, 213, 192)),
    ("AU", "Aluminum", "Satin", (189, 191, 193)),
    ("GR", "Gray", "Gloss", (160, 162, 162)),
    ("BR", "Brown", "Gloss", (92, 71, 57)),
    ("BL", "Black", "Gloss", (28, 28, 28)),
    ("MB", "Midnight Black", "Satin", (42, 42, 45)),
    # metal finishes: faceplate only (keypad buttons in a matching colour); "coming soon" on the 2021 datasheet
    ("CH", "Chrome", "Metal", (196, 200, 204)),
    ("MS", "Matte Stainless", "Metal", (172, 172, 168)),
    ("SN", "Satin Nickel", "Metal", (180, 175, 164)),
    ("VB", "Venetian Bronze", "Metal", (84, 66, 52)),
]
SELECTED = "SW"


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def main(out):
    S = 4                                   # supersample
    W, H = 1860 * S // 2, 1406 * S // 2     # card proportion 232.4 x 175.8
    im = Image.new("RGB", (W, H), "white")
    d = ImageDraw.Draw(im)
    f_name = ImageFont.truetype(FONTS + "Montserrat-Medium.ttf", 23 * S)
    f_code = ImageFont.truetype(FONTS + "Montserrat-Regular.ttf", 20 * S)
    f_name_s = ImageFont.truetype(FONTS + "Montserrat-Medium.ttf", 21 * S)
    f_sel = ImageFont.truetype(FONTS + "Montserrat-SemiBold.ttf", 19 * S)
    cols, cw = 5, 72 * S
    ch = round(cw * 119.99 / 74.88)
    gx = (W - cols * cw) // (cols + 1)
    rowgap = 104 * S
    rows = (len(COLOURS) + cols - 1) // cols
    top = (H - (rows * ch + (rows - 1) * rowgap + 70 * S)) // 2 + 18 * S
    for i, (code, name, finish, rgb) in enumerate(COLOURS):
        r, c = divmod(i, cols)
        n = min(cols, len(COLOURS) - r * cols)          # a short last row is centred
        x = (W - n * cw - (n - 1) * gx) // 2 + c * (cw + gx)
        y = top + r * (ch + rowgap)
        edge = shade(rgb, 0.86) if sum(rgb) > 300 else shade(rgb, 1.6)
        if finish == "Metal" and c == 0:
            d.text((W // 2, y - 14 * S), "METAL FACEPLATES  ·  PLATE ONLY", font=f_sel, fill=(120, 120, 120), anchor="mb")
        if finish == "Metal":                            # a soft vertical sheen
            for k in range(ch):
                t = 1.12 - 0.24 * k / ch
                d.line([x, y + k, x + cw, y + k], fill=shade(rgb, t))
            d.rectangle([x, y, x + cw, y + ch], outline=shade(rgb, 0.8), width=S)
        else:
            d.rectangle([x, y, x + cw, y + ch], fill=rgb, outline=(205, 205, 200) if sum(rgb) > 600 else edge, width=S)
        ow, oh = cw * 0.46, ch * 0.54        # keypad opening, from the manufacturer photo
        ox, oy = x + (cw - ow) / 2, y + (ch - oh) / 2
        d.rectangle([ox, oy, ox + ow, oy + oh], outline=edge, width=S)
        cx = x + cw / 2
        d.text((cx, y + ch + 12 * S), name, font=f_name_s if finish == "Metal" else f_name, fill=(40, 40, 40), anchor="mt")
        d.text((cx, y + ch + 44 * S), f"{finish} · {code}", font=f_code, fill=(120, 120, 120), anchor="mt")
        if code == SELECTED:
            d.rectangle([x - 7 * S, y - 7 * S, x + cw + 7 * S, y + ch + 7 * S], outline=(176, 141, 87), width=2 * S)
            d.text((cx, y - 12 * S), "AS QUOTED", font=f_sel, fill=(176, 141, 87), anchor="mb")
    im.resize((W // 2, H // 2), Image.LANCZOS).save(out)


if __name__ == "__main__":
    main(sys.argv[1])
