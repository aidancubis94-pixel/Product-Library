"""Product pictures for the Marine Parade FF&E, taken from the manufacturers' datasheets in spec-sheets/.

    python3 projects/5-marine-parade-avalon/scripts/prep_pictures.py     (from the repo root)

Each image is pulled out of its datasheet, cleaned (white background, trimmed) and placed on a canvas of the
card's picture proportion at the same fill, so a product and its other colour print at the same size.
"""
import os

import numpy as np
import pymupdf
from PIL import Image, ImageFilter
from scipy import ndimage

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
SPEC = os.path.join(ROOT, "spec-sheets")
OUT = os.path.join(ROOT, "projects", "5-marine-parade-avalon", "ffe", "pictures")
ASPECT = (232.4 * 0.86) / (175.8 * 0.84)   # the picture area of a card
FILL = 0.92                                # share of the canvas the product takes in its limiting direction


def extract(pdf, xref):
    doc = pymupdf.open(os.path.join(SPEC, pdf))
    pix = pymupdf.Pixmap(doc, xref)
    if pix.n - pix.alpha > 3:
        pix = pymupdf.Pixmap(pymupdf.csRGB, pix)
    im = Image.frombytes("RGBA" if pix.alpha else "RGB", (pix.width, pix.height), pix.samples)
    smask = next((i[1] for p in doc for i in p.get_images(full=True) if i[0] == xref), 0)
    if smask:
        m = pymupdf.Pixmap(doc, smask)
        alpha = Image.frombytes("L", (m.width, m.height), m.samples).resize(im.size)
        im = im.convert("RGB")
        im.putalpha(alpha)
    if im.mode == "RGBA":
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255))
        bg.alpha_composite(im)
        im = bg
    return im.convert("RGB")


def black_to_white(im, thresh=40):
    """Replace a black studio background (connected to the corners) with white."""
    a = np.asarray(im).astype(int)
    lab, _ = ndimage.label(a.max(axis=2) < thresh)
    corners = {lab[0, 0], lab[0, -1], lab[-1, 0], lab[-1, -1]} - {0}
    bg = ndimage.binary_dilation(np.isin(lab, list(corners)), iterations=1)
    m = Image.fromarray(((~bg) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.7))
    return Image.composite(im, Image.new("RGB", im.size, "white"), m)


def trim(im, level=245):
    box = im.convert("L").point(lambda v: 255 if v < level else 0).getbbox()
    return im.crop(box) if box else im


def place(im, fill=FILL):
    """Centre on a white canvas of the card's picture proportion, at a fixed fill."""
    w, h = im.size
    if w / h > ASPECT:
        cw = round(w / fill)
        ch = round(cw / ASPECT)
    else:
        ch = round(h / fill)
        cw = round(ch * ASPECT)
    c = Image.new("RGB", (cw, ch), "white")
    c.paste(im, ((cw - w) // 2, (ch - h) // 2))
    return c


def save(im, name):
    path = os.path.join(OUT, name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path)
    print("saved", os.path.relpath(path, ROOT), im.size)


def main():
    t5 = "touchscreens-intercom/control4-T5-in-wall_specsheet.pdf"
    save(place(trim(extract(t5, 210))), "control4-t5-8in-in-wall.png")            # White (gloss)
    save(place(trim(extract(t5, 208))), "colours/control4-t5-8in_MB.png")         # Midnight Black

    luma = "network-cameras/luma-820-turret-LUM-820-IP-TF_cutsheet.pdf"
    save(place(trim(extract(luma, 395))), "luma-820-turret-white.png")
    save(place(trim(extract(luma, 394))), "colours/luma-820-turret_black.png")

    triad = "audio-visual/triad-OD25-OD26_datasheet.pdf"
    save(place(trim(extract(triad, 556))), "triad-od26-white.png")
    save(place(trim(extract(triad, 552))), "colours/triad-od26_black.png")

    # DALI square grille (accessory): the catalogue shows it in a ceiling, so crop to the grille itself
    dali = "audio-visual/dali-phantom-E-series_catalogue-DE.pdf"
    grille = extract(dali, 57).crop((196, 66, 483, 353))
    save(place(grille, fill=0.8), "colours/dali-phantom-e_square-grille.png")

    sifer = "security/inner-range-SIFER-keypad-994725_datasheet.pdf"
    save(place(trim(black_to_white(extract(sifer, 11)))), "inner-range-sifer-994725.png")


if __name__ == "__main__":
    main()
