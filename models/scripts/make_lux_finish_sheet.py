"""Build a contact sheet of the Control4 Lux finish renders (needs Pillow and the renders to exist)."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
R = os.path.join(HERE, "..", "lighting", "control4-lux-wired-keypad", "renders")
FONT = os.path.join(HERE, "fonts", "Inter-SemiBold.otf")
names = {"SW": "Snow White", "WH": "White", "LA": "Light Almond", "BL": "Black", "BI": "Biscuit", "TP": "Taupe",
         "LG": "Light Gray", "SG": "Stone Gray", "AU": "Aluminum", "CF": "Coffee", "MB": "Midnight Black",
         "BS": "Antique Brass", "BZ": "Antique Bronze", "AG": "Ash Gray", "CH": "Chrome", "MS": "Matte Stainless",
         "SB": "Satin Bronze", "SN": "Satin Nickel", "VB": "Venetian Bronze"}
order = [(k, k) for k in ["WH", "LA", "BL", "SW", "BI", "TP", "LG", "SG", "AU", "CF", "MB"]] + \
        [("SW", p) for p in ["BS", "BZ", "AG", "CH", "MS", "SB", "SN", "VB"]]
T, cols = 360, 5
rows = (len(order) + cols - 1) // cols
sheet = Image.new("RGB", (cols * T, rows * (T + 46)), (245, 244, 241))
d = ImageDraw.Draw(sheet)
f, f2 = ImageFont.truetype(FONT, 17), ImageFont.truetype(FONT, 13)
for i, (k, p) in enumerate(order):
    im = Image.open(os.path.join(R, f"control4-lux-wired-keypad_1-1-1-1-1-1_{k}-{p}_front.png"))
    w, h = im.size
    im = im.crop((int(w * .17), int(h * .12), int(w * .83), int(h * .88))).resize((T, int(T * 0.76 / 0.66)))
    im = im.crop((0, (im.size[1] - T) // 2, T, (im.size[1] - T) // 2 + T))
    x, y = (i % cols) * T, (i // cols) * (T + 46)
    sheet.paste(im, (x, y))
    d.text((x + T / 2, y + T + 8), names[p] if k == p else f"{names[p]} plate", fill=(30, 30, 30), font=f, anchor="ma")
    d.text((x + T / 2, y + T + 28), f"buttons {k} / plate {p}", fill=(110, 110, 110), font=f2, anchor="ma")
out = os.path.join(R, "control4-lux-wired-keypad_finishes-sheet.png")
sheet.save(out)
print(out)
