"""Icônes météo stylisées (PNG RGBA) pour l'écran Waveshare, une par état `weather` de Home Assistant.

Usage : python3 meteo_icons.py <dossier_sortie> [taille]   (taille par défaut 48 px)
"""
import math, os, sys
from PIL import Image, ImageDraw, ImageFont

OUT = sys.argv[1]
SIZE = int(sys.argv[2]) if len(sys.argv) > 2 else 48
G = 48            # grille de dessin
S = 16            # suréchantillonnage
K = SIZE * S / G  # unités de grille -> pixels de travail

SUN = (255, 184, 107, 255)
MOON = (222, 224, 236, 255)
CLOUD = (205, 208, 228, 255)
CLOUD_BACK = (128, 132, 158, 255)
RAIN = (90, 200, 250, 255)
SNOW = (240, 242, 250, 255)
BOLT = (255, 205, 90, 255)
WARN = (255, 184, 107, 255)


def canvas():
    return Image.new("RGBA", (SIZE * S, SIZE * S), (0, 0, 0, 0))


def p(*v):
    return [x * K for x in v]


def sun(img, cx, cy, r, rays=True):
    d = ImageDraw.Draw(img)
    if rays:
        for i in range(8):
            a = math.radians(i * 45)
            x0, y0 = cx + math.cos(a) * (r + 3), cy + math.sin(a) * (r + 3)
            x1, y1 = cx + math.cos(a) * (r + 7), cy + math.sin(a) * (r + 7)
            d.line(p(x0, y0, x1, y1), fill=SUN, width=int(2.6 * K))
            for (x, y) in ((x0, y0), (x1, y1)):
                d.ellipse(p(x - 1.3, y - 1.3, x + 1.3, y + 1.3), fill=SUN)
    d.ellipse(p(cx - r, cy - r, cx + r, cy + r), fill=SUN)


def moon(img, cx, cy, r):
    layer = canvas()
    d = ImageDraw.Draw(layer)
    d.ellipse(p(cx - r, cy - r, cx + r, cy + r), fill=MOON)
    d.ellipse(p(cx - r * 0.35, cy - r * 1.25, cx + r * 1.55, cy + r * 0.6), fill=(0, 0, 0, 0))
    img.alpha_composite(layer)


def _cloud_shape(d, x, y, w, col, grow=0.0):
    h = w * 0.36
    d.rounded_rectangle(p(x - grow, y - h - grow, x + w + grow, y + grow), radius=(h / 2 + grow) * K, fill=col)
    for (cx, cy, r) in ((x + w * 0.32, y - h, w * 0.2), (x + w * 0.6, y - h - w * 0.02, w * 0.27)):
        d.ellipse(p(cx - r - grow, cy - r - grow, cx + r + grow, cy + r + grow), fill=col)


def cloud(img, x, y, w, col=CLOUD, gap=2.2):
    """Nuage dont le bas-gauche est en (x, y) et la largeur w (unités de grille).
    Une marge transparente de `gap` le détache de ce qui est dessous."""
    m = Image.new("L", img.size, 0)
    _cloud_shape(ImageDraw.Draw(m), x, y, w, 255, gap)
    a = img.getchannel("A")
    a.paste(0, (0, 0), m)
    img.putalpha(a)
    _cloud_shape(ImageDraw.Draw(img), x, y, w, col)


def drops(img, xs, y0, n_len=6, col=RAIN, slant=2.0, width=2.6):
    d = ImageDraw.Draw(img)
    for x in xs:
        d.line(p(x, y0, x - slant, y0 + n_len), fill=col, width=int(width * K))
        for (a, b) in ((x, y0), (x - slant, y0 + n_len)):
            d.ellipse(p(a - width / 2, b - width / 2, a + width / 2, b + width / 2), fill=col)


def flakes(img, pts, r=3.0):
    d = ImageDraw.Draw(img)
    for (x, y) in pts:
        for i in range(3):
            a = math.radians(i * 60 + 90)
            d.line(p(x - math.cos(a) * r, y - math.sin(a) * r, x + math.cos(a) * r, y + math.sin(a) * r),
                   fill=SNOW, width=int(1.6 * K))


def hail(img, pts, r=2.2):
    d = ImageDraw.Draw(img)
    for (x, y) in pts:
        d.ellipse(p(x - r, y - r, x + r, y + r), fill=RAIN)


def bolt(img, x, y):
    d = ImageDraw.Draw(img)
    d.polygon(p(x + 3, y, x - 3, y + 9, x + 1, y + 9, x - 2, y + 17, x + 6, y + 6, x + 2, y + 6, x + 5, y), fill=BOLT)


def wind(img, y0, col=CLOUD):
    d = ImageDraw.Draw(img)
    w = 2.8
    for (y, x0, x1, curl) in ((y0, 6, 34, 6), (y0 + 9, 6, 40, 5), (y0 + 18, 6, 28, 5)):
        d.line(p(x0, y, x1, y), fill=col, width=int(w * K))
        d.arc(p(x1 - curl, y - 2 * curl, x1 + curl, y), 270, 90 + 360, fill=col, width=int(w * K))
        d.ellipse(p(x0 - w / 2, y - w / 2, x0 + w / 2, y + w / 2), fill=col)


def fog(img):
    d = ImageDraw.Draw(img)
    for i, (x0, x1) in enumerate(((8, 40), (4, 36), (10, 42), (6, 30))):
        y = 14 + i * 7
        col = CLOUD if i % 2 == 0 else CLOUD_BACK
        d.rounded_rectangle(p(x0, y - 1.6, x1, y + 1.6), radius=1.6 * K, fill=col)


def warning(img):
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(p(22.4, 8, 25.6, 30), radius=1.6 * K, fill=WARN)
    d.polygon(p(24, 4, 44, 42, 4, 42), outline=WARN, width=int(3 * K))
    d.rectangle(p(22.4, 18, 25.6, 32), fill=WARN)
    d.ellipse(p(22, 35, 26, 39), fill=WARN)


ICONS = {}
def icon(name):
    def deco(f):
        ICONS[name] = f
        return f
    return deco

@icon("sunny")
def _(i): sun(i, 24, 24, 9)
@icon("clear-night")
def _(i): moon(i, 24, 24, 15)
@icon("partlycloudy")
def _(i): sun(i, 30, 16, 7); cloud(i, 5, 40, 30)
@icon("partlycloudy-night")
def _(i): moon(i, 31, 14, 10); cloud(i, 5, 40, 30)
@icon("cloudy")
def _(i): cloud(i, 17, 30, 26, CLOUD_BACK); cloud(i, 4, 41, 30)
@icon("rainy")
def _(i): cloud(i, 6, 28, 36); drops(i, (16, 25, 34), 33)
@icon("pouring")
def _(i): cloud(i, 6, 27, 36); drops(i, (13, 20, 27, 34, 41), 31, n_len=10)
@icon("snowy")
def _(i): cloud(i, 6, 28, 36); flakes(i, ((15, 36), (24, 41), (33, 36)))
@icon("snowy-rainy")
def _(i): cloud(i, 6, 28, 36); drops(i, (15, 33), 33); flakes(i, ((24, 39),))
@icon("hail")
def _(i): cloud(i, 6, 28, 36); hail(i, ((15, 36), (24, 41), (33, 36)))
@icon("lightning")
def _(i): cloud(i, 6, 28, 36); bolt(i, 22, 27)
@icon("lightning-rainy")
def _(i): cloud(i, 6, 28, 36); bolt(i, 22, 27); drops(i, (12, 36), 33)
@icon("fog")
def _(i): fog(i)
@icon("windy")
def _(i): wind(i, 15)
@icon("windy-variant")
def _(i): cloud(i, 16, 22, 26, CLOUD_BACK); wind(i, 25)
@icon("exceptional")
def _(i): warning(i)


os.makedirs(OUT, exist_ok=True)
out = {}
for name, f in ICONS.items():
    img = canvas(); f(img)
    img = img.resize((SIZE, SIZE), Image.LANCZOS)
    img.save(f"{OUT}/{name.replace('-', '_')}.png")
    out[name] = img

# planche de contrôle sur fond néomorphique (x2)
cols, cell = 4, 120
rows = math.ceil(len(out) / cols)
sheet = Image.new("RGB", (cols * cell * 2, rows * cell * 2), (30, 33, 48))
d = ImageDraw.Draw(sheet)
f = ImageFont.truetype("/usr/share/fonts/opentype/inter/Inter-Regular.otf", 22)
for k, (name, img) in enumerate(out.items()):
    cx, cy = (k % cols) * cell * 2 + cell, (k // cols) * cell * 2 + cell - 16
    big = img.resize((SIZE * 2, SIZE * 2), Image.LANCZOS)
    sheet.paste(big, (cx - SIZE, cy - SIZE), big)
    d.text((cx, cy + SIZE + 26), name, font=f, fill=(128, 132, 158), anchor="mm")
sheet.save(f"{OUT}/_planche.png")
print(len(out), "icônes")
